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
* **Keep Awake:** Keeps your iPhone screen from locking while Safari is in the foreground.

### On Your PC (`https://localhost:8443/qr`)
* View a crisp QR code, live connection status, and toggle **Fit / Fill** or **Mirror Output** from your PC browser.

### Command-Line Options (Optional)
You can pass custom settings to `server.py` (or edit `start.bat`):

```powershell
.\.venv\Scripts\python.exe server.py --width 1920 --height 1080 --fps 30 --port 8443 --fit fill
```

---

## 3. Using This on a Different Windows PC

### Prerequisites on the New PC
1. **Python 3.10+** (check **"Add Python to PATH"** during installation).
2. **OBS Studio** (installs the **OBS Virtual Camera** driver; you do not need to keep OBS open).

### Copy & Setup Steps
1. Copy the `iphone-webcam` folder to the new PC, **excluding** `.venv\` and `certs\` (both are machine-specific).
   * Files to copy: `server.py`, `cert_utils.py`, `requirements.txt`, `start.bat`, `HOW_TO_USE.md`, and the `static\` folder.
2. Open PowerShell or Command Prompt inside the copied folder and run:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\pip.exe install -r requirements.txt
   ```
3. Double-click `start.bat` and allow Python in **Windows Defender Firewall** on **Private networks** when prompted.
4. Scan the new QR code with your iPhone and accept the new local certificate in Safari (**Show Details → Visit this website**).

---

## 4. Troubleshooting

* **iPhone can't open the page:**
  * Confirm both devices are on the same Wi-Fi (not Guest Wi-Fi with client isolation).
  * Check Windows Firewall and allow Python on Private networks.
* **Black screen in Zoom / Meet:**
  * Make sure **OBS Virtual Camera** is selected in the app's video settings and your iPhone shows **Streaming to PC** (green dot).
* **Garbled QR code in Command Prompt:**
  * Open `https://localhost:8443/qr` in your PC browser to scan a clean QR code.
