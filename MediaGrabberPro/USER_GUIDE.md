# 📖 User Guide - MediaGrabber Pro

Learn how to use MediaGrabber Pro to download individual videos, whole playlists, and Facebook videos/reels.

---

## 1. IDM-Style Floating Bar on Videos (Normal, Theater & Fullscreen Mode)

1. When playing any video on **YouTube** or **Facebook**:
   - At the top-right corner of the video player, you will see the classic IDM floating bar:
     ```text
     [ ▶ Download this video  |  ▼  |  ?  |  ✖ ]
     ```
   - It remains visible and interactive in **Normal mode**, **Theater mode**, and **Full-Screen mode** (`pool mode`).
2. **Hovering** over the bar shows the tooltip:
   ```text
   Download this video with MediaGrabber (6 MP4 files)
   ```
3. **Clicking the bar or `▼`** opens the numbered quality menu directly below it (identical to IDM):
   - `Download all (Playlist / Batch)` *(if playlist or multiple videos present)*
   - `1. [Video Title] ... MP4 file, quality 1080p HD`
   - `2. [Video Title] ... MP4 file, quality 720p HD`
   - `3. [Video Title] ... MP4 file, quality 480p`
   - `4. [Video Title] ... MP4 file, quality 360p`
   - `5. [Video Title] ... Audio only (MP3 / High Bitrate)`
4. Simply click any resolution: the download immediately begins in the background at top speed!

---

## 2. Hovering Over YouTube Search Results & Feed Video Cards

1. Search for any topic on YouTube or browse your home feed.
2. When you hover your mouse cursor over any video thumbnail card, the floating `▶ Download this video` bar smoothly slides in at the top-right of that thumbnail card.
3. Click it to choose resolution and download that video directly without even opening the watch page!

---

## 3. Facebook Video & Reels Floating Downloader

1. On Facebook search results, video watch feeds, or reels:
   - Each playing video container automatically displays the IDM bar at the top-right corner.
   - Hover and click to select 1080p/720p/Audio or download the whole reel.
   - Works using your active browser session so private/restricted group reels download without authorization roadblocks.

---

## 4. Downloading Full YouTube Playlists / Batch

1. Open any YouTube playlist page (`https://www.youtube.com/playlist?list=...`) OR a video playing within a playlist (`&list=...`).
2. Click the **📋 Download Playlist** button located in the playlist header or next to the player controls.
3. An interactive **Playlist Downloader Modal** will pop up on your screen:
   - Displays the playlist title, total video count, and individual video cards (thumbnails + titles + durations).
   - Has a **Select All / Deselect All** checkbox at the top.
   - You can check or uncheck individual videos you want or do not want.
4. Click **⬇️ Download Selected Videos**:
   - The extension sends all chosen links to your local server queue.
   - Videos download sequentially in the background without freezing your browser.

---

## 3. Grabbing Facebook Page Videos & Reels

1. Open any Facebook Page's **Videos tab** (`facebook.com/<page>/videos`), **Reels tab**, or a reel viewer.
2. Look for the floating **🎯 Grab Page Videos** button on the bottom-right corner (or inline under the video player).
3. Click **Grab Page Videos**:
   - The extension scans the page DOM, collects all unique Facebook video & reel links.
   - Shows a selector modal with all detected links.
   - Click **Download All / Selected** to send them directly to your local downloader.
4. If Facebook requires authentication, your browser's existing logged-in session is used automatically—preventing any login blocks or bot detection!

---

## 4. Manual Link Download via Popup

If you ever copy a link from WhatsApp, Telegram, or another tab:
1. Click the **MediaGrabber Pro** extension icon in your browser toolbar.
2. Paste the URL into the input field (`https://www.youtube.com/...` or `https://www.facebook.com/...`).
3. Select your preferred quality:
   - **Best Quality (Auto-merge 4K/1080p + Best Audio)**
   - **1080p Only**
   - **720p (Faster / Smaller Size)**
   - **Audio Only (MP3 / Best M4A)**
4. Click **Download Now**.
5. Monitor real-time status and active downloads right inside the popup list!

---

## 5. Where are my files saved?

All downloaded videos are automatically saved to:
```text
C:\Users\rajan\Downloads\Video
```
You can customize this path anytime in `server/config.json` or directly in the Extension Popup Settings!
