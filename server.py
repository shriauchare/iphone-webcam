"""iPhone-to-Windows Virtual Webcam Server using WebRTC + OBS Virtual Camera."""

import argparse
import asyncio
import json
import logging
import ssl
from pathlib import Path

import av
import numpy as np
import pyvirtualcam
import qrcode
from aiohttp import web
from aiortc import RTCPeerConnection, RTCSessionDescription

from cert_utils import ensure_self_signed_cert, get_local_ip

ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
CERTS_DIR = ROOT / "certs"

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s: %(message)s")
logger = logging.getLogger("iphone-webcam")


def make_qr_svg(url: str) -> str:
    """Render a crisp inline SVG QR code without requiring Pillow."""
    qr = qrcode.QRCode(border=2)
    qr.add_data(url)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    size = len(matrix)
    rects = []
    for r, row in enumerate(matrix):
        for c, cell in enumerate(row):
            if cell:
                rects.append(f'<rect x="{c}" y="{r}" width="1" height="1"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="240" height="240" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#ffffff"/>'
        f'<g fill="#111111">{"".join(rects)}</g></svg>'
    )


def format_frame(
    frame: av.VideoFrame,
    target_w: int,
    target_h: int,
    fit_mode: str,
    mirror: bool,
) -> np.ndarray:
    """Convert an incoming VideoFrame to target_w x target_h RGB without stretching."""
    src_w, src_h = frame.width, frame.height

    if src_w == target_w and src_h == target_h:
        img = frame.to_ndarray(format="rgb24")
        return np.ascontiguousarray(np.fliplr(img) if mirror else img)

    scale = (
        min(target_w / src_w, target_h / src_h)
        if fit_mode == "fit"
        else max(target_w / src_w, target_h / src_h)
    )
    scaled_w = max(2, int(round(src_w * scale)) & ~1)
    scaled_h = max(2, int(round(src_h * scale)) & ~1)

    resized = frame.reformat(width=scaled_w, height=scaled_h, format="rgb24").to_ndarray()
    if mirror:
        resized = np.fliplr(resized)

    if fit_mode == "fit":
        canvas = np.zeros((target_h, target_w, 3), dtype=np.uint8)
        x_off = (target_w - scaled_w) // 2
        y_off = (target_h - scaled_h) // 2
        canvas[y_off : y_off + scaled_h, x_off : x_off + scaled_w] = resized
        return canvas

    # Center-crop for "fill" mode
    x_off = max(0, (scaled_w - target_w) // 2)
    y_off = max(0, (scaled_h - target_h) // 2)
    cropped = resized[y_off : y_off + target_h, x_off : x_off + target_w]
    return np.ascontiguousarray(cropped)


class VirtualCamStreamer:
    """Manages a single active WebRTC peer connection and feeds frames to pyvirtualcam."""

    def __init__(self, width: int, height: int, fps: int, fit_mode: str = "fit") -> None:
        self.width = width
        self.height = height
        self.fps = fps
        self.fit_mode = fit_mode
        self.mirror = False
        self.cam: pyvirtualcam.Camera | None = None
        self.active_pc: RTCPeerConnection | None = None
        self.video_task: asyncio.Task | None = None
        self._lock = asyncio.Lock()

    def start_camera(self) -> None:
        if self.cam is None:
            self.cam = pyvirtualcam.Camera(
                width=self.width,
                height=self.height,
                fps=self.fps,
                fmt=pyvirtualcam.PixelFormat.RGB,
            )
            self.send_blank_frame()
            logger.info(
                "Virtual camera started: %s (%dx%d @ %dfps)",
                self.cam.device,
                self.width,
                self.height,
                self.fps,
            )

    def send_blank_frame(self) -> None:
        if self.cam is not None:
            blank = np.full((self.height, self.width, 3), 18, dtype=np.uint8)
            self.cam.send(blank)

    def stop_camera(self) -> None:
        if self.cam is not None:
            self.send_blank_frame()
            self.cam.close()
            self.cam = None
            logger.info("Virtual camera closed.")

    async def replace_peer_connection(self, pc: RTCPeerConnection) -> None:
        async with self._lock:
            if self.video_task is not None and not self.video_task.done():
                self.video_task.cancel()
                try:
                    await self.video_task
                except asyncio.CancelledError:
                    pass
                self.video_task = None

            if self.active_pc is not None:
                await self.active_pc.close()
                self.active_pc = None

            self.active_pc = pc

    async def consume_video_track(self, track, pc: RTCPeerConnection) -> None:
        """Read frames from the incoming WebRTC track and write them to pyvirtualcam."""
        frame_count = 0
        try:
            while True:
                frame = await track.recv()
                if self.cam is None:
                    continue

                img = format_frame(
                    frame,
                    self.width,
                    self.height,
                    self.fit_mode,
                    self.mirror,
                )
                self.cam.send(img)
                frame_count += 1
                if frame_count == 1:
                    logger.info("Receiving live video from iPhone (%dx%d)!", frame.width, frame.height)
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            logger.info("Video stream ended (%s).", exc)
        finally:
            if self.active_pc is pc:
                self.send_blank_frame()
                logger.info("iPhone disconnected (virtual cam cleared).")


def print_banner(url: str, pc_url: str, cam_device: str, width: int, height: int, fps: int) -> None:
    qr = qrcode.QRCode(border=1)
    qr.add_data(url)
    qr.make(fit=True)

    print("\n" + "=" * 60)
    print("  iPhone Webcam Server Running")
    print(f"  Virtual Camera : {cam_device} ({width}x{height} @ {fps}fps)")
    print(f"  Open on iPhone : {url}")
    print(f"  PC Dashboard   : {pc_url}")
    print("=" * 60)
    qr.print_ascii(invert=True)
    print("  First-time Safari note:")
    print("  Tap 'Show Details' -> 'Visit this website' to trust the")
    print("  local self-signed certificate.")
    print("  Press Ctrl+C to stop.")
    print("=" * 60 + "\n")


def create_app(streamer: VirtualCamStreamer, iphone_url: str) -> web.Application:
    app = web.Application()
    qr_svg = make_qr_svg(iphone_url)

    async def index(_request: web.Request) -> web.FileResponse:
        return web.FileResponse(STATIC_DIR / "index.html")

    async def pc_dashboard(_request: web.Request) -> web.Response:
        html = (STATIC_DIR / "pc.html").read_text(encoding="utf-8")
        html = html.replace("{{IPHONE_URL}}", iphone_url).replace("{{QR_SVG}}", qr_svg)
        return web.Response(text=html, content_type="text/html")

    async def health(_request: web.Request) -> web.Response:
        return web.json_response(
            {
                "status": "ok",
                "camera": streamer.cam.device if streamer.cam else None,
                "resolution": f"{streamer.width}x{streamer.height}",
                "fps": streamer.fps,
                "fit_mode": streamer.fit_mode,
                "mirror": streamer.mirror,
                "connected": streamer.active_pc is not None
                and streamer.active_pc.connectionState == "connected",
            }
        )

    async def settings(request: web.Request) -> web.Response:
        data = await request.json()
        if "fit_mode" in data and data["fit_mode"] in ("fit", "fill"):
            streamer.fit_mode = data["fit_mode"]
        if "mirror" in data and isinstance(data["mirror"], bool):
            streamer.mirror = data["mirror"]
        return web.json_response(
            {"fit_mode": streamer.fit_mode, "mirror": streamer.mirror}
        )

    async def offer(request: web.Request) -> web.Response:
        params = await request.json()
        rtc_offer = RTCSessionDescription(sdp=params["sdp"], type=params["type"])

        pc = RTCPeerConnection()
        await streamer.replace_peer_connection(pc)

        @pc.on("connectionstatechange")
        async def on_connectionstatechange() -> None:
            logger.info("WebRTC connection state: %s", pc.connectionState)
            if pc.connectionState in ("failed", "closed", "disconnected"):
                await pc.close()

        @pc.on("track")
        def on_track(track) -> None:
            logger.info("Track received: %s", track.kind)
            if track.kind == "video":
                streamer.video_task = asyncio.create_task(
                    streamer.consume_video_track(track, pc)
                )

        await pc.setRemoteDescription(rtc_offer)
        answer = await pc.createAnswer()
        await pc.setLocalDescription(answer)

        for _ in range(50):
            if pc.iceGatheringState == "complete":
                break
            await asyncio.sleep(0.05)

        return web.Response(
            content_type="application/json",
            text=json.dumps(
                {
                    "sdp": pc.localDescription.sdp,
                    "type": pc.localDescription.type,
                }
            ),
        )

    async def on_shutdown(_app: web.Application) -> None:
        if streamer.video_task is not None and not streamer.video_task.done():
            streamer.video_task.cancel()
        if streamer.active_pc is not None:
            await streamer.active_pc.close()
        streamer.stop_camera()

    app.router.add_get("/", index)
    app.router.add_get("/qr", pc_dashboard)
    app.router.add_get("/pc", pc_dashboard)
    app.router.add_get("/health", health)
    app.router.add_post("/settings", settings)
    app.router.add_post("/offer", offer)
    app.on_shutdown.append(on_shutdown)
    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Use your iPhone as a Windows webcam.")
    parser.add_argument("--port", type=int, default=8443, help="HTTPS port (default: 8443)")
    parser.add_argument("--width", type=int, default=1280, help="Virtual cam width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Virtual cam height (default: 720)")
    parser.add_argument("--fps", type=int, default=30, help="Virtual cam FPS (default: 30)")
    parser.add_argument(
        "--fit",
        choices=("fit", "fill"),
        default="fit",
        help="Aspect ratio handling: 'fit' (bars) or 'fill' (crop) (default: fit)",
    )
    args = parser.parse_args()

    lan_ip = get_local_ip()
    cert_path, key_path = ensure_self_signed_cert(CERTS_DIR, lan_ip)

    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ssl_context.load_cert_chain(certfile=str(cert_path), keyfile=str(key_path))

    streamer = VirtualCamStreamer(
        width=args.width,
        height=args.height,
        fps=args.fps,
        fit_mode=args.fit,
    )
    streamer.start_camera()

    iphone_url = f"https://{lan_ip}:{args.port}"
    pc_url = f"https://localhost:{args.port}/qr"
    cam_name = streamer.cam.device if streamer.cam else "Unknown"
    print_banner(iphone_url, pc_url, cam_name, args.width, args.height, args.fps)

    app = create_app(streamer, iphone_url)
    web.run_app(app, host="0.0.0.0", port=args.port, ssl_context=ssl_context, print=None)


if __name__ == "__main__":
    main()
