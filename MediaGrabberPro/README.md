# 🚀 MediaGrabber Pro

**MediaGrabber Pro** is an all-in-one local-first media extraction & automated downloader suite consisting of a **Browser Extension (Google Chrome & Microsoft Edge)** and a high-performance **Local PC Companion Server (Python + yt-dlp + ffmpeg)**.

---

## 🌟 Why MediaGrabber Pro?

| Feature | Cloud Downloaders | MediaGrabber Pro (Local + Extension) |
| :--- | :--- | :--- |
| **IP Ban / CAPTCHA Protection** | ❌ High risk (Cloud IPs blocked by YouTube/Meta) | ✅ Zero risk (Uses your residential IP & session) |
| **Video Quality** | ❌ Usually capped at 720p / watermarked | ✅ True Max Quality (4K, 1080p 60fps, Remuxed MP4) |
| **Playlist Batch Downloading** | ❌ Limited or requires paid subscriptions | ✅ Full visual checklist modal with Select All |
| **Facebook Video / Reel Grabber** | ❌ Fails on login/private/token gates | ✅ Scrapes & grabs all video links directly from DOM |
| **Speed & Storage** | ❌ Double download (Cloud $\rightarrow$ PC) | ✅ Direct download to your local drive |

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph Browser["🌐 Browser (Chrome / Edge)"]
        YT["YouTube Video & Playlist Pages"]
        FB["Facebook Pages & Reels"]
        CS["Content Script (DOM Injector)"]
        MODAL["Playlist / Batch Selection Modal"]
        POPUP["Extension Popup Manager"]

        YT -->|Auto-detect Video & Playlist| CS
        FB -->|Auto-scan Video Links & Reels| CS
        CS -->|Interactive Dialog| MODAL
        MODAL -->|Send Selected URLs| POPUP
    end

    subgraph LocalPC["💻 Local PC Companion Server (Port 8765)"]
        API["Flask HTTP Server (REST + CORS)"]
        ENGINE["yt-dlp Engine + Worker Pool"]
        FFMPEG["FFmpeg Remuxer (Audio + Video)"]
        QUEUE["Thread-Safe Download Queue"]

        API --> QUEUE
        QUEUE --> ENGINE
        ENGINE --> FFMPEG
    end

    subgraph Storage["📁 Local Hard Drive"]
        FOLDER["C:\\Users\\rajan\\Downloads\\Video"]
        FFMPEG --> FOLDER
    end

    POPUP -->|HTTP POST /api/download| API
    CS -->|HTTP POST /api/download| API
    POPUP -->|HTTP GET /api/status| API
```

---

## 📂 Project Directory Structure

```text
MediaGrabberPro/
├── README.md                 # Project Overview & Architecture (this file)
├── INSTALLATION_GUIDE.md     # Step-by-step setup for Extension & Server
├── USER_GUIDE.md             # How to download YouTube & Facebook videos
├── API_SPECIFICATION.md      # REST API endpoints & schemas
├── TROUBLESHOOTING.md        # Solutions for common errors & edge cases
├── start_server.bat          # 1-Click launcher for Windows
├── server/
│   ├── server.py             # Flask local companion server & yt-dlp worker
│   ├── requirements.txt      # Python dependencies
│   └── config.json           # Output folder & quality configurations
└── extension/
    ├── manifest.json         # Chrome Extension Manifest V3
    ├── content.js            # YouTube & Facebook DOM injector
    ├── content.css           # UI styling for buttons, modals & toasts
    ├── popup.html            # Extension popup GUI
    ├── popup.css             # Popup GUI styling
    ├── popup.js              # Popup logic & server health poller
    └── icons/                # Extension icon assets
        ├── icon16.png
        ├── icon48.png
        └── icon128.png
```

---

## ⚡ Quick Start

1. **Start the Local Server**: Double-click `start_server.bat` (or run `python server/server.py`).
2. **Install Extension**: Open `chrome://extensions/` $\rightarrow$ Enable **Developer mode** $\rightarrow$ Click **Load unpacked** $\rightarrow$ Select `MediaGrabberPro/extension`.
3. **Download**:
   - Open any **YouTube Video** or **Playlist** $\rightarrow$ Click the green **Download** button.
   - Open any **Facebook Page** or **Reels** $\rightarrow$ Click the blue **Grab Videos** button.

---

## 📄 Documentation Links
- [Installation Guide](file:///C:/Users/rajan/Downloads/Clipping/MediaGrabberPro/INSTALLATION_GUIDE.md)
- [User Guide](file:///C:/Users/rajan/Downloads/Clipping/MediaGrabberPro/USER_GUIDE.md)
- [API Specification](file:///C:/Users/rajan/Downloads/Clipping/MediaGrabberPro/API_SPECIFICATION.md)
- [Troubleshooting](file:///C:/Users/rajan/Downloads/Clipping/MediaGrabberPro/TROUBLESHOOTING.md)
