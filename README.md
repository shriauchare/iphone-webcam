# iPhone Webcam for Windows

Use your iPhone as a wireless webcam on Windows via Safari (WebRTC) and OBS Virtual Camera.

## How to Run

1. Double-click `start.bat` (or run `.venv\Scripts\python.exe server.py`).
2. Scan the QR code shown in the terminal with your iPhone Camera.
3. The first time Safari opens the `https://...` page, tap **Show Details → Visit this website** (this trusts the local self-signed certificate).
4. Tap **Start Camera** on your iPhone.
5. In Zoom, Google Meet, Teams, or Discord, select **OBS Virtual Camera** as your video input.

## Options

```powershell
.\.venv\Scripts\python.exe server.py --width 1920 --height 1080 --fps 30 --port 8443
```
