# 🛠️ Installation & Setup Guide

This guide walks you through setting up both parts of **MediaGrabber Pro**:
1. **Local PC Companion Server** (Handles downloads at top speed using `yt-dlp` and `ffmpeg`).
2. **Browser Extension** (Injects download buttons directly on YouTube and Facebook).

---

## Part 1: Local PC Companion Server Setup

### Prerequisites
- **Python 3.10+** (Already installed on your PC)
- **yt-dlp** & **FFmpeg** (Already installed and verified on your PC)
- **Flask** & **Flask-Cors** (Already installed on your PC)

### 🚀 100% Automatic Silent Background Mode (Like Real IDM - Already Active!)
We configured MediaGrabber Pro to run silently in the background:
- **No black command prompt window**: Uses `pythonw.exe` to run completely in the background without any visible window.
- **Starts automatically with Windows**: Added to Windows Startup (`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\MediaGrabberPro_AutoStart.vbs`).
- Whenever you turn on your PC or open Chrome/Edge, **the local server is ALREADY running and online automatically**!
- You never need to touch or launch any `.bat` file again.

---

### Useful Control Scripts (Optional):
- **`install_autostart.bat`**: Re-enables automatic background startup if ever disabled.
- **`stop_server.bat`**: Stops the background server process if you ever want to turn it off.
- **`uninstall_autostart.bat`**: Removes the auto-start entry from Windows Startup.
- **`start_server.bat`**: Optional manual debug console window if you want to see live terminal logs.

---

## Part 2: Browser Extension Setup (Chrome / Brave / Edge)

The extension uses **Manifest V3** and can be loaded into any Chromium-based browser in under 30 seconds.

### Step-by-Step Instructions:
1. Open your browser (**Google Chrome** or **Microsoft Edge**).
2. In the address bar, type:
   - For Chrome: `chrome://extensions/`
   - For Edge: `edge://extensions/`
   and press **Enter**.
3. In the top-right corner, toggle **Developer mode** to **ON** (active).
4. Click the **Load unpacked** button in the top-left corner.
5. In the file picker dialog, browse to and select the folder:
   ```text
   C:\Users\rajan\Downloads\Clipping\MediaGrabberPro\extension
   ```
6. Click **Select Folder**.
7. The **MediaGrabber Pro** extension will now appear in your extensions list!
8. Click the puzzle piece icon (Extensions) in your browser toolbar and click the **Pin** 📌 icon next to **MediaGrabber Pro** for easy access.

---

## Part 3: Verify the Connection

1. Click on the pinned **MediaGrabber Pro** icon in your browser toolbar.
2. In the popup, check the top status pill:
   - 🟢 **Local Server: Connected (127.0.0.1:8765)** $\rightarrow$ Everything is ready!
   - 🔴 **Server Offline** $\rightarrow$ Check that `start_server.bat` is running.

You are now fully set up to download videos and playlists!
