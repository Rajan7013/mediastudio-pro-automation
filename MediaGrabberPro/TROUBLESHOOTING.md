# 🔧 Troubleshooting & FAQ

Common questions, error resolutions, and best practices for **MediaGrabber Pro**.

---

## 1. Extension says: "Server Offline (127.0.0.1:8765)"

### Cause:
The local Python server is not currently running.

### Fix:
1. Go to `C:\Users\rajan\Downloads\Clipping\MediaGrabberPro`.
2. Double-click `start_server.bat`.
3. Verify that the console window shows `Server running at: http://127.0.0.1:8765`.
4. Refresh your browser page or reopen the extension popup.

---

## 2. Facebook Videos fail to download or return "Private Video" error

### Cause:
Facebook frequently requires an active session or cookies to view high-resolution streams for private groups or specific reels.

### Fix:
`yt-dlp` can read your active browser cookies automatically:
- In `server/config.json`, set:
  ```json
  "browser_cookies": "chrome"
  ```
  (or `"edge"` if using Microsoft Edge).
- Restart the server. Now any video your logged-in browser can view will download seamlessly!

---

## 3. FFmpeg was not found or audio/video are separate files

### Cause:
FFmpeg must be installed and in the system PATH so that `yt-dlp` can merge 1080p/4K video tracks with AAC/Opus audio tracks into a clean `.mp4`.

### Verification:
Open PowerShell and run:
```powershell
ffmpeg -version
```
If FFmpeg is detected (version 2025/2026 is already installed on this machine), `yt-dlp` will automatically merge the streams without any extra action.

---

## 4. YouTube Playlist only loads 100 videos

### Cause:
YouTube limits unauthenticated playlist requests to 100 items per page.

### Fix:
The companion server passes `--flat-playlist` to retrieve complete playlists with thousands of videos in just 2-3 seconds.

---

## 5. Changing the Default Download Folder

### Option A: Via Extension Popup
Open the extension popup $\rightarrow$ click the ⚙️ Settings icon $\rightarrow$ update the folder path $\rightarrow$ click Save.

### Option B: Via `config.json`
Edit `C:\Users\rajan\Downloads\Clipping\MediaGrabberPro\server\config.json`:
```json
{
  "download_dir": "D:\\MyVideos",
  "default_quality": "best",
  "max_concurrent_downloads": 3
}
```
Restart `start_server.bat`.
