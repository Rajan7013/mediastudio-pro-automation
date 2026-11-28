import os
import sys
import subprocess
import json
import time
import uuid
import threading
import queue
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import yt_dlp
import publisher_engine

# --- Initialization & Config ---
BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "config.json"
COOKIES_FILE = BASE_DIR / "cookies.txt"

DEFAULT_CONFIG = {
    "download_dir": r"C:\Users\rajan\Downloads\Video",
    "default_quality": "best",
    "max_concurrent_downloads": 2,
    "browser_cookies": "none"  # "chrome", "edge", "firefox", or "none"
}

def load_config():
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                return {**DEFAULT_CONFIG, **cfg}
        except Exception as e:
            print(f"[!] Error reading config.json: {e}")
    return DEFAULT_CONFIG.copy()

def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception as e:
        print(f"[!] Error saving config.json: {e}")

config = load_config()
os.makedirs(config["download_dir"], exist_ok=True)

app = Flask("MediaGrabberProServer")
CORS(app, resources={r"/api/*": {"origins": "*"}})

# --- Task Queue & Tracking ---
tasks_lock = threading.Lock()
tasks = {}  # task_id -> dict
download_queue = queue.Queue()

def update_task(task_id, **kwargs):
    with tasks_lock:
        if task_id in tasks:
            tasks[task_id].update(kwargs)

def format_speed(bps):
    if not bps:
        return "0 KB/s"
    if bps >= 1024 * 1024:
        return f"{bps / (1024 * 1024):.1f} MB/s"
    return f"{bps / 1024:.1f} KB/s"

def format_eta(seconds):
    if seconds is None:
        return "--"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h}h {m}m {s}s"
    return f"{m}m {s}s"

def make_progress_hook(task_id):
    def hook(d):
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes") or 0
            percent = (downloaded / total * 100) if total > 0 else 0
            speed = format_speed(d.get("speed"))
            eta = format_eta(d.get("eta"))
            filename = os.path.basename(d.get("filename", ""))
            update_task(
                task_id,
                status="downloading",
                progress_percent=round(percent, 1),
                speed=speed,
                eta=eta,
                filename=filename
            )
        elif status == "finished":
            filename = os.path.basename(d.get("filename", ""))
            update_task(
                task_id,
                status="processing",
                progress_percent=99.0,
                eta="Merging audio/video...",
                filename=filename
            )
    return hook

def download_worker():
    while True:
        task_id = download_queue.get()
        if task_id is None:
            break

        with tasks_lock:
            task = tasks.get(task_id)

        if not task or task.get("cancelled"):
            download_queue.task_done()
            continue

        url = task["url"]
        quality = task.get("quality", config.get("default_quality", "best"))
        out_dir = task.get("custom_dir") or config.get("download_dir", r"C:\Users\rajan\Downloads\Video")
        os.makedirs(out_dir, exist_ok=True)

        update_task(task_id, status="starting", progress_percent=0.0)

        # Build format selector based on quality
        if quality == "audio_only":
            fmt = "bestaudio/best"
        elif quality.endswith("p") and quality[:-1].isdigit():
            h = quality[:-1]
            fmt = f"bestvideo[height<={h}]+bestaudio/best[height<={h}]/best"
        else:  # "best"
            fmt = "bestvideo+bestaudio/best"

        node_path = r"C:\Program Files\nodejs\node.exe"
        ydl_opts = {
            "format": fmt,
            "outtmpl": os.path.join(out_dir, "%(title)s.%(ext)s"),
            "merge_output_format": "mp4" if quality != "audio_only" else "mp3",
            "progress_hooks": [make_progress_hook(task_id)],
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "js_runtimes": {
                "node": {"path": node_path} if os.path.exists(node_path) else {}
            },
        }

        # Apply synced cookies if available
        if COOKIES_FILE.exists() and COOKIES_FILE.stat().st_size > 50:
            ydl_opts["cookiefile"] = str(COOKIES_FILE)
        else:
            # Fallback to browser cookies if configured
            b_cookies = config.get("browser_cookies", "none")
            if b_cookies in ["chrome", "edge", "firefox"]:
                ydl_opts["cookiesfrombrowser"] = (b_cookies,)

        try:
            # Extract info first to get clean title
            extract_opts = {
                "quiet": True,
                "skip_download": True,
                "noplaylist": True,
                "js_runtimes": {"node": {}},
            }
            if "cookiefile" in ydl_opts:
                extract_opts["cookiefile"] = ydl_opts["cookiefile"]
            elif "cookiesfrombrowser" in ydl_opts:
                extract_opts["cookiesfrombrowser"] = ydl_opts["cookiesfrombrowser"]

            with yt_dlp.YoutubeDL(extract_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                title = info.get("title", "Video")
                thumbnail = info.get("thumbnail")
                update_task(task_id, title=title, thumbnail=thumbnail)

            # Perform the actual download
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            update_task(
                task_id,
                status="completed",
                progress_percent=100.0,
                speed="--",
                eta="Done"
            )
        except Exception as e:
            print(f"[!] Download failed for {url}: {e}")
            update_task(
                task_id,
                status="failed",
                error=str(e),
                eta="Failed"
            )
        finally:
            download_queue.task_done()

# Start background worker threads
for _ in range(max(1, config.get("max_concurrent_downloads", 2))):
    t = threading.Thread(target=download_worker, daemon=True)
    t.start()

# --- REST API Endpoints ---

@app.route("/api/status", methods=["GET"])
def get_status():
    with tasks_lock:
        active = sum(1 for t in tasks.values() if t["status"] in ["starting", "downloading", "processing"])
        queued = sum(1 for t in tasks.values() if t["status"] == "queued")
    return jsonify({
        "status": "online",
        "version": "1.0.0",
        "download_dir": config.get("download_dir"),
        "yt_dlp_version": getattr(getattr(yt_dlp, "version", None), "__version__", getattr(yt_dlp, "__version__", "2026.08.19")),
        "active_downloads": active,
        "queue_length": queued,
        "total_tracked": len(tasks)
    })

@app.route("/api/download", methods=["POST"])
def enqueue_download():
    data = request.get_json(force=True) or {}
    urls = data.get("urls", [])
    if isinstance(urls, str):
        urls = [urls]

    # Support single "url" key
    if "url" in data and data["url"] not in urls:
        urls.append(data["url"])

    urls = [u.strip() for u in urls if u and u.strip()]
    if not urls:
        return jsonify({"success": False, "error": "No URLs provided"}), 400

    quality = data.get("quality", config.get("default_quality", "best"))
    custom_dir = data.get("custom_dir")

    task_ids = []
    for u in urls:
        tid = f"task_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        with tasks_lock:
            tasks[tid] = {
                "task_id": tid,
                "url": u,
                "title": "Resolving video info...",
                "thumbnail": "",
                "status": "queued",
                "progress_percent": 0.0,
                "speed": "--",
                "eta": "--",
                "filename": "",
                "quality": quality,
                "custom_dir": custom_dir,
                "created_at": time.time(),
                "error": None
            }
        download_queue.put(tid)
        task_ids.append(tid)

    return jsonify({
        "success": True,
        "queued_count": len(task_ids),
        "task_ids": task_ids,
        "message": f"Successfully queued {len(task_ids)} download task(s)"
    })

FORMATS_CACHE = {}

@app.route("/api/sync-cookies", methods=["POST"])
def sync_cookies():
    try:
        data = request.get_json(force=True) or {}
        cookie_text = data.get("cookies", "")
        if cookie_text and len(cookie_text) > 20:
            with open(COOKIES_FILE, "w", encoding="utf-8") as f:
                f.write(cookie_text)
            print(f"[*] Successfully synced {len(cookie_text)} bytes of browser cookies to {COOKIES_FILE.name}")
            return jsonify({"success": True})
        return jsonify({"success": False, "error": "Empty cookie payload"})
    except Exception as e:
        print(f"[!] Error syncing cookies: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/formats", methods=["POST"])
def get_formats():
    data = request.get_json(force=True) or {}
    url = data.get("url", "").strip()
    if not url:
        return jsonify({"success": False, "error": "Missing URL"}), 400

    # Fast in-memory cache hit (< 1ms)
    if url in FORMATS_CACHE:
        return jsonify(FORMATS_CACHE[url])

    try:
        node_path = r"C:\Program Files\nodejs\node.exe"
        ydl_opts = {
            "skip_download": True,
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "socket_timeout": 8,
            "js_runtimes": {
                "node": {"path": node_path} if os.path.exists(node_path) else {}
            }
        }
        if COOKIES_FILE.exists() and COOKIES_FILE.stat().st_size > 50:
            ydl_opts["cookiefile"] = str(COOKIES_FILE)
        else:
            b_cookies = config.get("browser_cookies", "none")
            if b_cookies in ["chrome", "edge", "firefox"]:
                ydl_opts["cookiesfrombrowser"] = (b_cookies,)

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        title = info.get("title", "Video")
        raw_formats = info.get("formats", [])
        
        # Deduplicate standard resolutions
        seen_res = set()
        resolutions = []
        
        for f in raw_formats:
            h = f.get("height")
            ext = f.get("ext", "mp4")
            vcodec = f.get("vcodec", "none")
            
            if h and h >= 144 and vcodec != "none":
                res_key = f"{h}p"
                if res_key not in seen_res:
                    seen_res.add(res_key)
                    filesize = f.get("filesize") or f.get("filesize_approx")
                    size_mb = f"{filesize / (1024*1024):.1f} MB" if filesize else None
                    label_suffix = ""
                    if h >= 4320: label_suffix = " 8K Ultra HD"
                    elif h >= 2160: label_suffix = " 4K Ultra HD"
                    elif h >= 1440: label_suffix = " 2K QHD"
                    elif h >= 1080: label_suffix = " Full HD"
                    elif h >= 720: label_suffix = " HD"

                    resolutions.append({
                        "height": h,
                        "label": f"MP4 file, quality {h}p{label_suffix}",
                        "quality_tag": f"{h}p",
                        "size": size_mb
                    })

        # Sort highest resolution first
        resolutions.sort(key=lambda x: x["height"], reverse=True)
        
        # Always include audio-only option
        resolutions.append({
            "height": 0,
            "label": "Audio only (MP3 / High Bitrate M4A)",
            "quality_tag": "audio_only",
            "size": None
        })

        result = {
            "success": True,
            "title": title,
            "thumbnail": info.get("thumbnail"),
            "duration": info.get("duration"),
            "formats": resolutions
        }
        FORMATS_CACHE[url] = result
        return jsonify(result)
    except Exception as e:
        # Fallback to standard presets if network inspection fails
        return jsonify({
            "success": True,
            "title": "Video",
            "formats": [
                {"height": 1080, "label": "MP4 file, quality 1080p HD", "quality_tag": "1080p"},
                {"height": 720, "label": "MP4 file, quality 720p HD", "quality_tag": "720p"},
                {"height": 480, "label": "MP4 file, quality 480p", "quality_tag": "720p"},
                {"height": 360, "label": "MP4 file, quality 360p", "quality_tag": "720p"},
                {"height": 0, "label": "Audio only (MP3 / High Bitrate)", "quality_tag": "audio_only"}
            ],
            "fallback": True,
            "error": str(e)
        })

@app.route("/api/playlist-info", methods=["POST"])
def extract_playlist():
    data = request.get_json(force=True) or {}
    url = data.get("url", "").strip()
    if not url:
        return jsonify({"success": False, "error": "Missing URL"}), 400

    try:
        node_path = r"C:\Program Files\nodejs\node.exe"
        ydl_opts = {
            "extract_flat": True,
            "skip_download": True,
            "quiet": True,
            "no_warnings": True,
            "playlistend": 150,
            "js_runtimes": {
                "node": {"path": node_path} if os.path.exists(node_path) else {}
            }
        }
        if COOKIES_FILE.exists() and COOKIES_FILE.stat().st_size > 50:
            ydl_opts["cookiefile"] = str(COOKIES_FILE)
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            res = ydl.extract_info(url, download=False)

        title = res.get("title", "Playlist")
        entries = res.get("entries") or []

        videos = []
        for e in entries:
            if not e:
                continue
            vid_id = e.get("id") or ""
            vid_url = e.get("url") or (f"https://www.youtube.com/watch?v={vid_id}" if vid_id else "")
            
            # Duration format
            dur_sec = e.get("duration")
            dur_str = "--:--"
            if dur_sec:
                m, s = divmod(int(dur_sec), 60)
                dur_str = f"{m:02d}:{s:02d}"

            # Thumbnail fallback
            thumbs = e.get("thumbnails") or []
            thumb_url = thumbs[-1].get("url") if thumbs else (f"https://i.ytimg.com/vi/{vid_id}/hqdefault.jpg" if vid_id else "")

            videos.append({
                "id": vid_id,
                "url": vid_url,
                "title": e.get("title") or "Untitled Video",
                "duration": dur_str,
                "thumbnail": thumb_url
            })

        return jsonify({
            "success": True,
            "title": title,
            "video_count": len(videos),
            "videos": videos
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/queue", methods=["GET"])
def get_queue():
    with tasks_lock:
        task_list = sorted(list(tasks.values()), key=lambda x: x.get("created_at", 0), reverse=True)
    return jsonify({
        "success": True,
        "tasks": task_list[:50]  # Return last 50 tasks
    })

@app.route("/api/clear-completed", methods=["POST"])
def clear_completed():
    global tasks
    with tasks_lock:
        tasks = {tid: t for tid, t in tasks.items() if t["status"] not in ["completed", "failed"]}
    return jsonify({"success": True, "message": "Completed and failed tasks cleared"})

@app.route("/api/fs/browse", methods=["GET", "POST"])
def fs_browse():
    data = request.get_json(silent=True) or {}
    req_path = request.args.get("path") or data.get("path") or config.get("download_dir") or str(Path.home() / "Downloads")
    
    # Resolve logical drives on Windows
    drives = []
    if sys.platform == "win32":
        try:
            import string
            from ctypes import windll
            bitmask = windll.kernel32.GetLogicalDrives()
            for letter in string.ascii_uppercase:
                if bitmask & 1:
                    drive_str = f"{letter}:\\"
                    if os.path.exists(drive_str):
                        drives.append(drive_str)
                bitmask >>= 1
        except Exception:
            drives = ["C:\\"]
    
    # Common shortcuts
    home = Path.home()
    shortcuts = [
        {"name": "Downloads", "path": str(home / "Downloads")},
        {"name": "Videos", "path": str(home / "Videos")},
        {"name": "Desktop", "path": str(home / "Desktop")},
        {"name": "Documents", "path": str(home / "Documents")},
    ]
    shortcuts = [s for s in shortcuts if os.path.isdir(s["path"])]

    # Validate path
    p = Path(req_path)
    if not p.exists() or not p.is_dir():
        p = home / "Downloads"
        if not p.exists():
            p = home

    # List subdirectories
    subfolders = []
    try:
        with os.scandir(str(p)) as it:
            for entry in it:
                try:
                    if entry.is_dir(follow_symlinks=False) and not entry.name.startswith("."):
                        subfolders.append(entry.name)
                except (PermissionError, OSError):
                    pass
        subfolders.sort(key=lambda s: s.lower())
    except (PermissionError, OSError):
        pass

    parent = str(p.parent) if p.parent != p else None

    return jsonify({
        "success": True,
        "current": str(p),
        "parent": parent,
        "drives": drives,
        "shortcuts": shortcuts,
        "folders": subfolders[:120]
    })

@app.route("/api/select-folder", methods=["POST"])
def select_folder():
    global config
    try:
        current = config.get("download_dir", r"C:\Users\rajan\Downloads\Video")
        picker_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "picker.py")
        res = subprocess.run(
            [sys.executable, picker_script, current],
            capture_output=True,
            text=True,
            timeout=120
        )
        selected_dir = res.stdout.strip()
        if selected_dir and os.path.isdir(selected_dir):
            selected_dir = os.path.normpath(selected_dir)
            config["download_dir"] = selected_dir
            os.makedirs(selected_dir, exist_ok=True)
            save_config(config)
            print(f"[*] Custom download folder set to: {selected_dir}")
            return jsonify({"success": True, "download_dir": selected_dir})
        return jsonify({"success": False, "cancelled": True, "download_dir": config.get("download_dir")})
    except Exception as e:
        print(f"[!] select_folder error: {e}")
        return jsonify({"success": False, "error": str(e), "download_dir": config.get("download_dir")})

@app.route("/api/config", methods=["GET", "POST"])
def manage_config():
    global config
    if request.method == "POST":
        data = request.get_json(force=True) or {}
        if "download_dir" in data and data["download_dir"].strip():
            config["download_dir"] = data["download_dir"].strip()
            os.makedirs(config["download_dir"], exist_ok=True)
        if "default_quality" in data and data["default_quality"] in ["best", "1080p", "720p", "audio_only"]:
            config["default_quality"] = data["default_quality"]
        if "browser_cookies" in data:
            config["browser_cookies"] = data["browser_cookies"]
        save_config(config)
        return jsonify({"success": True, "config": config})
    return jsonify({"success": True, "config": config})

# ==============================================================
# MEDIASTUDIO PUBLISHER API ENDPOINTS
# ==============================================================
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DASHBOARD_DIR = BASE_DIR / "dashboard"
DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)

@app.route("/dashboard")
@app.route("/dashboard/")
def serve_dashboard():
    return send_from_directory(DASHBOARD_DIR, "index.html")

@app.route("/dashboard/<path:filename>")
def serve_dashboard_static(filename):
    return send_from_directory(DASHBOARD_DIR, filename)

@app.route("/api/platforms/status", methods=["GET"])
def platforms_status():
    return jsonify({"success": True, "status": publisher_engine.get_platforms_status()})

@app.route("/api/posts", methods=["GET", "POST"])
def manage_posts():
    if request.method == "POST":
        data = request.get_json(force=True) or {}
        post = publisher_engine.create_post(data)
        return jsonify({"success": True, "post": post})
    status_filter = request.args.get("status")
    posts = publisher_engine.get_all_posts(status_filter)
    return jsonify({"success": True, "posts": posts})

@app.route("/api/posts/<post_id>", methods=["GET", "PUT", "DELETE"])
def single_post(post_id):
    if request.method == "GET":
        post = publisher_engine.get_post_by_id(post_id)
        if not post:
            return jsonify({"success": False, "error": "Post not found"}), 404
        return jsonify({"success": True, "post": post})

    elif request.method == "PUT":
        data = request.get_json(force=True) or {}
        updated = publisher_engine.update_post(post_id, data)
        if not updated:
            return jsonify({"success": False, "error": "Post not found"}), 404
        return jsonify({"success": True, "post": updated})

    elif request.method == "DELETE":
        deleted = publisher_engine.delete_post(post_id)
        return jsonify({"success": deleted})

@app.route("/api/posts/<post_id>/publish-now", methods=["POST"])
def publish_now(post_id):
    success, res = publisher_engine.publish_post_now(post_id)
    if not success:
        return jsonify({"success": False, "error": res}), 400
    return jsonify({"success": True, "post": res})

@app.route("/api/media/upload", methods=["POST"])
def upload_media_file():
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file uploaded"}), 400
    file = request.files["file"]
    if not file.filename:
        return jsonify({"success": False, "error": "Empty filename"}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    filename = f"media_{int(time.time())}_{uuid.uuid4().hex[:6]}{ext}"
    dest = UPLOAD_DIR / filename
    file.save(dest)

    return jsonify({
        "success": True,
        "path": str(dest),
        "filename": filename,
        "url": f"/api/media/file/{filename}"
    })

@app.route("/api/media/extract-frame", methods=["POST"])
def extract_video_frame():
    data = request.get_json(force=True) or {}
    video_path = data.get("video_path")
    timestamp = float(data.get("timestamp", 1.0))

    if not video_path:
        return jsonify({"success": False, "error": "Missing video_path"}), 400

    thumb_path, err = publisher_engine.extract_frame_from_video(video_path, timestamp)
    if err:
        return jsonify({"success": False, "error": err}), 500

    thumb_filename = os.path.basename(thumb_path)
    return jsonify({
        "success": True,
        "path": thumb_path,
        "url": f"/api/media/file/{thumb_filename}"
    })

@app.route("/api/media/downloaded", methods=["GET"])
def list_downloaded_videos():
    target_dir = Path(config.get("download_dir", r"C:\Users\rajan\Downloads\Video"))
    if not target_dir.exists():
        target_dir = Path.home() / "Downloads"

    videos = []
    valid_extensions = {".mp4", ".mkv", ".webm", ".mov", ".avi"}

    try:
        for entry in os.scandir(target_dir):
            if entry.is_file():
                ext = os.path.splitext(entry.name)[1].lower()
                if ext in valid_extensions:
                    stat = entry.stat()
                    videos.append({
                        "name": entry.name,
                        "path": str(Path(entry.path).resolve()),
                        "size_mb": round(stat.st_size / (1024 * 1024), 2),
                        "modified": int(stat.st_mtime)
                    })
        videos.sort(key=lambda x: x["modified"], reverse=True)
    except Exception as e:
        print(f"[!] Error listing downloaded media: {e}")

    return jsonify({
        "success": True,
        "directory": str(target_dir),
        "count": len(videos),
        "videos": videos[:50]
    })

@app.route("/api/media/file/<filename>")
def serve_media_file(filename):
    # Check uploads
    if (UPLOAD_DIR / filename).exists():
        return send_from_directory(UPLOAD_DIR, filename)
    # Check thumbnails
    thumb_dir = BASE_DIR / "thumbnails"
    if (thumb_dir / filename).exists():
        return send_from_directory(thumb_dir, filename)
    # Check download_dir
    dl_dir = Path(config.get("download_dir", ""))
    if dl_dir.exists() and (dl_dir / filename).exists():
        return send_from_directory(dl_dir, filename)
    return jsonify({"error": "File not found"}), 404

if __name__ == "__main__":
    PORT = 8765
    publisher_engine.start_scheduler()
    print("=" * 55)
    print("   🚀 MediaGrabber Pro - Local Companion Server")
    print("=" * 55)
    print(f"[*] Server running on : http://127.0.0.1:{PORT}")
    print(f"[*] Output directory  : {config.get('download_dir')}")
    print(f"[*] Engine ready      : yt-dlp + ffmpeg")
    print("=" * 55)
    print("[*] Waiting for browser extension requests...\n")
    app.run(host="127.0.0.1", port=PORT, threaded=True)
