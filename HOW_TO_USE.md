# How to Use iPhone Webcam

Use your iPhone as a wireless webcam on Windows with Zoom, Google Meet, Microsoft Teams, Discord, and OBS.

---

## 1. Daily Use (This PC)

1. **Start the server:** Double-click `start.bat` inside `F:\iphone-webcam`.
2. **Connect your iPhone:**
   * Make sure your iPhone and PC are on the **same Wi-Fi network**.
   * Scan the **QR code** shown in the terminal with your iPhone Camera (or open `https://localhost:8443/qr` on your PC browser for a larger QR code).
   * *First time only:* In Safari, tap **Show Details → Visit this website** to trust the local self-signed certificate.
3. **Start streaming:** Tap **Start Camera** on your iPhone.
4. **Select the webcam on your PC:** In Zoom, Meet, Teams, or Discord, choose **OBS Virtual Camera** as your camera.

---

## 2. Controls

### On Your iPhone (Safari)
* **Start / Stop Camera:** Starts or stops streaming to your PC.
* **Camera: Back / Front:** Switches between rear and front cameras.
* **Resolution:** Switch between `720p (Smooth)`, `1080p (HD)`, and `480p (Low Latency)`.
* **Zoom:** Slider appears automatically when your active lens supports digital zoom.
* **Flashlight:** Turns the rear LED torch on/off (back camera only).
* **PC Crop: Fit / Fill:**
  * **Fit:** Shows the full iPhone frame with black bars if needed (no cropping, no stretching).
  * **Fill:** Center-crops to fill 16:9 widescreen without stretching.
* **Mirror:** Flips the image horizontally (both on your iPhone preview and on your PC output).
* **Mode:** Switch between `Wi-Fi (WebRTC)` (default) and `USB / TCP` (for Android `adb reverse` over USB-C).
* **Keep Awake:** Keeps your iPhone screen from locking while Safari is in the foreground.

---

## 2B. Connecting via USB / USB-C (Optional)

You can still use **Wi-Fi** anytime, or connect over **USB**:

### Option A: USB Tethering (Works on Both iPhone & Android)
1. Plug your phone into your PC via USB / USB-C.
2. Enable **USB Tethering** (Android: *Settings → Hotspot & tethering → USB tethering*) or **Personal Hotspot** (iPhone: *Allow Others to Join*, with Apple Devices/iTunes installed on Windows).
3. Start `start.bat` — it automatically detects the USB network IP and prints it under `Alt / USB IP`. Open that URL on your phone with **Mode: Wi-Fi (WebRTC)**.

### Option B: Android USB-C Without Tethering (`adb reverse`)
1. Enable **USB Debugging** on your Android phone and plug in USB-C.
2. Run `start.bat`, then double-click `usb_android.bat`.
3. Open `https://localhost:8443/?mode=usb` in Android Chrome and tap **Start Camera**.

### On Your PC (`https://localhost:8443/qr`)
* View a crisp QR code, live connection status, and toggle **Fit / Fill** or **Mirror Output** from your PC browser.

### Command-Line Options (Optional)
You can pass custom settings to `server.py` (or edit `start.bat`):

```powershell
.\.venv\Scripts\python.exe server.py --width 1920 --height 1080 --fps 30 --port 8443 --fit fill
```

---

## 3. Using This on a Different Windows PC

### Easiest Way (GitHub + One-Click `setup.bat`)
1. Download or clone the repo on the new PC:
   ```powershell
   git clone https://github.com/shriauchare/iphone-webcam.git
   ```
   *(Or click **Code → Download ZIP** on GitHub and extract it.)*
2. Double-click **`setup.bat`** — it automatically checks/installs Python & OBS Studio (via `winget`), creates `.venv`, and installs all dependencies.
3. Double-click **`start.bat`** and allow Python in **Windows Defender Firewall** on **Private networks**.
4. Make sure your Wi-Fi is set to **Private** (not Public), scan the QR code, and accept the local certificate in Safari/Chrome.

---

## 4. Troubleshooting

* **iPhone can't open the page:**
  * Confirm both devices are on the same Wi-Fi (not Guest Wi-Fi with client isolation).
  * Check Windows Firewall and allow Python on Private networks.
* **Black screen in Zoom / Meet:**
  * Make sure **OBS Virtual Camera** is selected in the app's video settings and your iPhone shows **Streaming to PC** (green dot).
* **Garbled QR code in Command Prompt:**
  * Open `https://localhost:8443/qr` in your PC browser to scan a clean QR code.
