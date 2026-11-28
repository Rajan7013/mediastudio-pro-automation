# 🎬 MediaStudio Pro & MediaGrabber Pro

> **A Unified Cross-Platform Video Downloading, Scheduling & Publishing Studio for YouTube & Facebook.**  
> Includes a full-stack local web studio (**MediaStudio Pro**) + a Chrome companion extension (**MediaGrabber Pro**) powered by Python, Flask, SQLite, `yt-dlp`, FFmpeg, YouTube Data API v3, and Meta Graph API v21.0.

---

## ✨ Key Features

### 1. 🌐 MediaStudio Pro (Full-Stack Web Dashboard)
- **Unified Multi-Platform Publishing**: Publish or schedule videos, Shorts, and Reels simultaneously to **YouTube** (`YouTube Data API v3`) and **Facebook Pages** (`Meta Graph API v21.0`).
- **Smart Retry (Skip Already Published)**: If a post succeeds on YouTube but fails on Facebook (or vice versa), clicking **⚡ Retry** automatically skips the already-published platform and only retries the failed one.
- **1-Click Bulk Upload & Auto-Schedule**: Select multiple or all downloaded videos and schedule them across custom time intervals (30 mins, 1 hr, 2 hrs, 4 hrs, 6 hrs, 12 hrs, 1 day) or publish all immediately.
- **Auto-Filled Metadata**: Automatically populates **Title**, **Description**, and **`#Tags`** from downloaded videos for both single posts and bulk schedules.
- **Duplicate Upload Protection**: Detects exact matches on **Title + Description + `#Tags`** against existing published or scheduled posts, displays warning badges, and prevents accidental duplicate uploads.
- **Lightweight Built-In Preview Player**: Click any video thumbnail in **My Posts**, **Media Library**, or **Downloads** to preview with playback speed (`1x`–`2x`), zoom/ratio (`Fit`, `Fill`, `100%`, `125%`, `150%`), quality readout, subtitle toggle (`CC`), and live YouTube/Facebook status links.
- **Card & List View Toggles**: Switch smoothly between **Card Grid** and **List/Table** views across **Media Library**, **My Posts**, **Posts Queue**, and **Downloads**.
- **Visual Calendar & Live Queue**: Interactive monthly publishing calendar and real-time queue tracker.
- **Real Cross-Platform Analytics**: Live views, reach, publish rates, and top-performing content pulled directly from SQLite and YouTube APIs.
- **Mobile Responsive UI**: Includes a slide-out hamburger drawer and fixed mobile bottom navigation bar.

### 2. 🧩 MediaGrabber Pro (Chrome Extension)
- **In-Page IDM-Style Floating Bar**: Hover over any YouTube video, Short, playlist, channel tab, or Facebook Reel/video to download in `8K` / `4K` / `1080p` / `720p` / `480p` / `360p` / `MP3 Audio`.
- **Bulk Playlist, Mix & Channel Downloads**: Detects YouTube playlists (`/playlist?list=...`), watch mixes (`list=...`), and channel tabs (`/@handle/shorts`, `/@handle/videos`, `/@handle/streams`) and lets you select all or pick specific videos in one click.
- **Auto-Capture Metadata**: Every downloaded video automatically saves its **Title**, **Description**, and **`#Tags`** into `mediastudio.db`.
- **Full Queue Controls & Downloaded Tab**:
  - **`⏳ Queue` Tab**: One-click **Pause All**, **Resume All**, **Cancel All**, **Delete All**, plus per-video Pause/Cancel/Resume/Delete controls that cleanly drain background worker queues.
  - **`✅ Downloaded` Tab**: Lists completed downloads with a green **`✔`** badge, file size, metadata indicator, and one-click file deletion.
- **Automatic Cookie Sync**: Syncs browser session cookies cleanly to bypass YouTube bot checks (`yt-dlp` + Node.js JS challenge runtime).

---

## 🗂️ Project Structure

```text
├── start.py                     # Main entry point (starts unified server on port 8765)
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template (copy to .env)
├── backend/
│   ├── server.py                # Flask API, yt-dlp worker pool, queue & bulk engine
│   ├── publisher_engine.py      # YouTube Data API v3 & Facebook Reels Graph API v21.0
│   ├── analytics_engine.py      # Real database & channel analytics aggregator
│   └── picker.py                # Native Windows folder picker helper
├── db/
│   ├── schema.sql               # SQLite schema (posts, media_assets, video_metadata, settings)
│   └── database.py              # Thread-safe SQLite CRUD & metadata helpers
├── frontend/
│   ├── index.html               # Single-page dark glassmorphic studio UI
│   ├── css/style.css            # Responsive desktop + mobile styles
│   └── js/
│       ├── api.js               # REST API client
│       └── app.js               # UI state, Card/List views, Preview Player & Bulk Modal
└── MediaGrabberPro/
    └── extension/               # Chrome Manifest V3 extension (popup, content script, background)
```

---

## ⚡ Quickstart Setup

### 1. Prerequisites
- **Python 3.10+**
- **FFmpeg** installed and available in system `PATH`
- **Node.js** installed (used by `yt-dlp` for YouTube JS challenge solving)
- **Google Chrome** (for the MediaGrabber Pro extension)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment & Credentials
1. Copy `.env.example` to `.env` and fill in your Facebook Page ID & Page Access Token (`FACEBOOK_PAGE_ID`, `FACEBOOK_PAGE_ACCESS_TOKEN`).
2. Place your Google OAuth file (`client_secret_youtube.json`) in the project root and run `setup_youtube_and_upload.py` (or authenticate on first run) to generate `youtube_token.json`.

### 4. Start the Unified Server
```bash
python start.py
# Or directly:
python backend/server.py
```
Open **http://127.0.0.1:8765** in your browser.

### 5. Load the Chrome Extension
1. Open `chrome://extensions` in Google Chrome.
2. Enable **Developer mode** (top-right toggle).
3. Click **Load unpacked** and select the `MediaGrabberPro/extension` folder.
4. Pin **MediaGrabber Pro** to your toolbar.

---

## 🔒 Security Note
Never commit `.env`, `youtube_token.json`, `client_secret*.json`, `cookies.txt`, `db/*.db`, or downloaded media files. These are all excluded by `.gitignore`.
