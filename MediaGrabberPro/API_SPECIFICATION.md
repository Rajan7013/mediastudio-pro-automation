# 📡 API Specification - Local Companion Server

The local companion server runs an HTTP REST API on `http://127.0.0.1:8765` with full CORS headers enabled (`Access-Control-Allow-Origin: *`).

---

## Endpoints Summary

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/status` | Server health check and current configuration |
| `POST` | `/api/download` | Queue one or multiple video URLs for download |
| `POST` | `/api/playlist-info` | Extract metadata for all videos in a playlist without downloading |
| `GET` | `/api/queue` | Get live download queue and progress status |
| `POST` | `/api/cancel` | Cancel an ongoing or queued download task |
| `POST` | `/api/config` | Update download directory or default settings |

---

## 1. Server Health Check

### Request
```http
GET /api/status HTTP/1.1
Host: 127.0.0.1:8765
```

### Response
```json
{
  "status": "online",
  "version": "1.0.0",
  "download_dir": "C:\\Users\\rajan\\Downloads\\Video",
  "yt_dlp_version": "2026.08.19",
  "ffmpeg_available": true,
  "active_downloads": 0,
  "queue_length": 0
}
```

---

## 2. Queue Download Task(s)

### Request
```http
POST /api/download HTTP/1.1
Host: 127.0.0.1:8765
Content-Type: application/json

{
  "urls": [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://www.facebook.com/reel/1234567890"
  ],
  "quality": "best", // "best" | "1080p" | "720p" | "audio_only"
  "custom_dir": null // optional custom directory
}
```

### Response
```json
{
  "success": true,
  "queued_count": 2,
  "task_ids": ["task_1700720000_1", "task_1700720000_2"],
  "message": "2 tasks added to download queue"
}
```

---

## 3. Extract Playlist Info

Extracts playlist video titles, thumbnails, and URLs without starting a download, allowing the extension to render a checklist modal.

### Request
```http
POST /api/playlist-info HTTP/1.1
Host: 127.0.0.1:8765
Content-Type: application/json

{
  "url": "https://www.youtube.com/playlist?list=PLDRQWCVGVkEs"
}
```

### Response
```json
{
  "success": true,
  "title": "Superhit Movie Scenes & Real Facts",
  "video_count": 4,
  "videos": [
    {
      "id": "8r3p2jPot68",
      "url": "https://www.youtube.com/watch?v=8r3p2jPot68",
      "title": "Superhit Movie Scene #1",
      "duration": "00:45",
      "thumbnail": "https://i.ytimg.com/vi/8r3p2jPot68/hqdefault.jpg"
    }
  ]
}
```

---

## 4. Get Queue & Progress

### Request
```http
GET /api/queue HTTP/1.1
Host: 127.0.0.1:8765
```

### Response
```json
{
  "tasks": [
    {
      "task_id": "task_1",
      "url": "https://www.youtube.com/watch?v=...",
      "title": "Action Movie Climax Scene",
      "status": "downloading", // "queued" | "downloading" | "completed" | "failed"
      "progress_percent": 68.4,
      "speed": "8.5MB/s",
      "eta": "4s",
      "filename": "Action Movie Climax Scene.mp4"
    }
  ]
}
```
