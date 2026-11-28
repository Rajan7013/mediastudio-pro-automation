# ==========================================================
# MediaStudio Pro - Unified Companion & Publisher Server
# Serves High-Fidelity Frontend, API & Media Engine
# ==========================================================

import os
import re
import sys
import subprocess
import json
import time
import uuid
import threading
import queue
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory, render_template_string
from flask_cors import CORS
import yt_dlp

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
FRONTEND_DIR = ROOT_DIR / "frontend"
UPLOAD_DIR = BASE_DIR / "uploads"
THUMB_DIR = BASE_DIR / "thumbnails"
COOKIES_FILE = ROOT_DIR / "cookies.txt"

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from db import database
import publisher_engine
import analytics_engine

# --- Configuration ---
CONFIG_FILE = ROOT_DIR / "config.json"
DEFAULT_CONFIG = {
    "download_dir": r"C:\Users\rajan\Downloads\Automation",
    "default_quality": "best",
    "max_concurrent_downloads": 2,
    "browser_cookies": "none"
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
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
THUMB_DIR.mkdir(parents=True, exist_ok=True)

app = Flask("MediaStudioProServer", static_folder=str(FRONTEND_DIR), static_url_path="")
CORS(app, resources={r"/api/*": {"origins": "*"}})

# --- Task Queue for MediaGrabber Downloads ---
tasks_lock = threading.Lock()
tasks = {}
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
    if m >= 60:
        h, m = divmod(m, 60)
        return f"{h}h {m}m"
    return f"{m}m {s}s"

class DownloadCancelled(Exception):
    pass

class DownloadPaused(Exception):
    pass

def drain_download_queue():
    while True:
        try:
            download_queue.get_nowait()
            download_queue.task_done()
        except queue.Empty:
            break

def is_task_aborted(task_id):
    with tasks_lock:
        t = tasks.get(task_id)
        if not t or t.get("cancelled"):
            return "cancelled"
        if t.get("paused"):
            return "paused"
    return None

def build_ydl_opts(task_id, custom_dir, quality):
    out_dir = Path(custom_dir) if custom_dir else Path(config.get("download_dir", r"C:\Users\rajan\Downloads\Automation"))
    out_dir.mkdir(parents=True, exist_ok=True)

    def hook(d):
        abort_reason = is_task_aborted(task_id)
        if abort_reason == "cancelled":
            raise DownloadCancelled("Download cancelled by user")
        if abort_reason == "paused":
            raise DownloadPaused("Download paused by user")

        if d['status'] == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
            downloaded = d.get('downloaded_bytes') or 0
            percent = (downloaded / total * 100) if total > 0 else 0
            speed = format_speed(d.get('speed'))
            eta = format_eta(d.get('eta'))
            update_task(task_id,
                status="downloading",
                progress_percent=round(percent, 1),
                speed=speed,
                eta=eta,
                filename=os.path.basename(d.get('filename', ''))
            )
        elif d['status'] == 'finished':
            update_task(task_id,
                status="processing",
                progress_percent=99,
                speed="--",
                eta="Merging...",
                filename=os.path.basename(d.get('filename', ''))
            )

    fmt = "bestvideo+bestaudio/best"
    if quality == "audio_only" or quality in ["audio", "mp3"]:
        fmt = "bestaudio/best"
    elif quality.endswith("p") and quality[:-1].isdigit():
        h = int(quality[:-1])
        fmt = f"bestvideo[height<={h}]+bestaudio/best[height<={h}]/bestvideo+bestaudio/best"
    else:
        fmt = "bestvideo+bestaudio/best"

    node_path = r"C:\Program Files\nodejs\node.exe"
    opts = {
        'format': fmt,
        'outtmpl': str(out_dir / '%(title)s.%(ext)s'),
        'progress_hooks': [hook],
        'quiet': True,
        'no_warnings': True,
        'merge_output_format': 'mp4' if quality != "audio_only" else "mp3",
        'noplaylist': True,
        'js_runtimes': {
            'node': {'path': node_path} if os.path.exists(node_path) else {}
        }
    }

    if COOKIES_FILE.exists() and COOKIES_FILE.stat().st_size > 50:
        opts['cookiefile'] = str(COOKIES_FILE)

    return opts

def worker_loop():
    while True:
        try:
            task_id, url, quality, custom_dir = download_queue.get()
            abort_reason = is_task_aborted(task_id)
            if abort_reason:
                continue

            update_task(task_id, status="starting")
            opts = build_ydl_opts(task_id, custom_dir, quality)

            extracted_meta = {}
            with yt_dlp.YoutubeDL(opts) as ydl:
                try:
                    info = ydl.extract_info(url, download=False)
                    title = info.get('title', url)
                    desc = info.get('description') or ''
                    raw_tags = info.get('tags') or []
                    hash_tags = re.findall(r"#([A-Za-z0-9_\u0900-\u097F]+)", f"{title} {desc}")
                    combined_tags = []
                    seen_lower = set()
                    for tg in list(raw_tags) + hash_tags:
                        clean_tg = str(tg).strip().lstrip("#")
                        if clean_tg and clean_tg.lower() not in seen_lower:
                            seen_lower.add(clean_tg.lower())
                            combined_tags.append(clean_tg)
                        if len(combined_tags) >= 25:
                            break
                    dur_sec = info.get('duration')
                    dur_str = f"{int(dur_sec)//60:02d}:{int(dur_sec)%60:02d}" if dur_sec else ""
                    prep_path = Path(ydl.prepare_filename(info))
                    final_ext = ".mp3" if quality == "audio_only" else ".mp4"
                    final_path = str(prep_path.with_suffix(final_ext).resolve())
                    extracted_meta = {
                        "file_path": final_path,
                        "filename": Path(final_path).name,
                        "title": title,
                        "description": desc,
                        "tags": combined_tags,
                        "source_url": url,
                        "thumbnail_url": info.get("thumbnail") or "",
                        "duration": dur_str
                    }
                    update_task(task_id, title=title)
                except Exception:
                    pass

                if is_task_aborted(task_id):
                    raise DownloadCancelled("Aborted before download")

                ydl.download([url])

            if not is_task_aborted(task_id):
                if extracted_meta:
                    fp = extracted_meta["file_path"]
                    # Fallback if file kept original extension
                    if not os.path.exists(fp):
                        alt_name = tasks.get(task_id, {}).get("filename", "")
                        if alt_name:
                            out_dir = Path(custom_dir) if custom_dir else Path(config.get("download_dir", r"C:\Users\rajan\Downloads\Automation"))
                            cand = out_dir / alt_name
                            if cand.exists():
                                fp = str(cand.resolve())
                    database.save_video_metadata(
                        fp,
                        Path(fp).name,
                        extracted_meta["title"],
                        extracted_meta["description"],
                        extracted_meta["tags"],
                        extracted_meta["source_url"],
                        extracted_meta["thumbnail_url"],
                        extracted_meta["duration"]
                    )
                    if os.path.exists(fp):
                        database.add_media_asset({
                            "name": extracted_meta["title"],
                            "file_path": fp,
                            "file_type": "video",
                            "size_mb": round(os.path.getsize(fp) / (1024 * 1024), 2),
                            "duration": extracted_meta["duration"],
                            "source": "download"
                        })
                update_task(task_id, status="completed", progress_percent=100, speed="--", eta="Done")
                database.add_notification("success", "Download Complete", f"Downloaded: {tasks.get(task_id, {}).get('title', url)}")
        except DownloadCancelled:
            with tasks_lock:
                if task_id in tasks:
                    tasks[task_id]["status"] = "cancelled"
                    tasks[task_id]["speed"] = "--"
                    tasks[task_id]["eta"] = "Cancelled"
        except DownloadPaused:
            with tasks_lock:
                if task_id in tasks:
                    tasks[task_id]["status"] = "paused"
                    tasks[task_id]["speed"] = "--"
                    tasks[task_id]["eta"] = "Paused"
        except Exception as e:
            abort_reason = is_task_aborted(task_id)
            if abort_reason == "cancelled":
                with tasks_lock:
                    if task_id in tasks:
                        tasks[task_id]["status"] = "cancelled"
                        tasks[task_id]["speed"] = "--"
                        tasks[task_id]["eta"] = "Cancelled"
            elif abort_reason == "paused":
                with tasks_lock:
                    if task_id in tasks:
                        tasks[task_id]["status"] = "paused"
                        tasks[task_id]["speed"] = "--"
                        tasks[task_id]["eta"] = "Paused"
            else:
                err_msg = str(e)
                print(f"[!] Download worker error: {err_msg}")
                update_task(task_id, status="failed", progress_percent=0, speed="--", eta="Failed", error=err_msg)
                database.add_notification("error", "Download Failed", f"Failed: {err_msg}")
        finally:
            download_queue.task_done()

for _ in range(config.get("max_concurrent_downloads", 2)):
    threading.Thread(target=worker_loop, daemon=True).start()

# ==========================================================
# FRONTEND ROUTES
# ==========================================================
@app.route("/")
@app.route("/dashboard")
@app.route("/dashboard/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/<path:path>")
def serve_static(path):
    file_path = FRONTEND_DIR / path
    if file_path.exists():
        return send_from_directory(FRONTEND_DIR, path)
    return send_from_directory(FRONTEND_DIR, "index.html")

# ==========================================================
# MEDIA / FILES SERVING
# ==========================================================
@app.route("/api/media/file/<filename>")
def serve_media_file(filename):
    # Check uploads
    if (UPLOAD_DIR / filename).exists():
        return send_from_directory(UPLOAD_DIR, filename)
    # Check thumbnails
    if (THUMB_DIR / filename).exists():
        return send_from_directory(THUMB_DIR, filename)
    # Check download_dir
    dl_dir = Path(config.get("download_dir", r"C:\Users\rajan\Downloads\Automation"))
    if dl_dir.exists() and (dl_dir / filename).exists():
        return send_from_directory(dl_dir, filename)
    # Check root dir
    if (ROOT_DIR / filename).exists():
        return send_from_directory(ROOT_DIR, filename)
    return jsonify({"error": "File not found"}), 404

# ==========================================================
# PLATFORMS & SERVER STATUS
# ==========================================================
@app.route("/api/status", methods=["GET"])
def get_status():
    with tasks_lock:
        active = sum(1 for t in tasks.values() if t["status"] in ["starting", "downloading", "processing"])
    return jsonify({
        "status": "online",
        "active_downloads": active,
        "queue_length": download_queue.qsize(),
        "total_tracked": len(tasks),
        "version": "2.0.0",
        "yt_dlp_version": yt_dlp.version.__version__,
        "download_dir": config.get("download_dir")
    })

@app.route("/api/platforms/status", methods=["GET"])
def platforms_status():
    return jsonify({"success": True, "status": publisher_engine.get_platforms_status()})

# ==========================================================
# POSTS CRUD & DUPLICATE PROTECTION
# ==========================================================
def _normalize_post_signature(title, description, tags):
    t_norm = re.sub(r"\s+", " ", (title or "").strip()).lower()
    d_norm = re.sub(r"\s+", " ", (description or "").strip()).lower()
    if isinstance(tags, str):
        tags = [x.strip() for x in re.split(r"[\s,]+", tags) if x.strip()]
    tags_norm = tuple(sorted(set(str(x).strip().lstrip("#").lower() for x in (tags or []) if str(x).strip())))
    return (t_norm, d_norm, tags_norm)

def find_duplicate_post(title, description, tags, existing_posts=None):
    target_sig = _normalize_post_signature(title, description, tags)
    if not target_sig[0]:
        return None
    posts = existing_posts if existing_posts is not None else database.get_all_posts()
    for p in posts:
        if p.get("status") not in ("scheduled", "publishing", "published"):
            continue
        p_sig = _normalize_post_signature(p.get("title"), p.get("description"), p.get("tags"))
        if p_sig == target_sig:
            return {
                "id": p.get("id"),
                "title": p.get("title"),
                "status": p.get("status"),
                "scheduled_time": p.get("scheduled_time") or ""
            }
    return None

@app.route("/api/posts/check-duplicates", methods=["POST"])
def check_post_duplicates():
    data = request.get_json(force=True) or {}
    items = data.get("items")
    existing = database.get_all_posts()
    if items is None:
        dup = find_duplicate_post(data.get("title"), data.get("description"), data.get("tags"), existing)
        return jsonify({"success": True, "is_duplicate": bool(dup), "existing_post": dup})
    results = []
    for it in items:
        dup = find_duplicate_post(it.get("title"), it.get("description"), it.get("tags"), existing)
        results.append({"is_duplicate": bool(dup), "existing_post": dup})
    return jsonify({"success": True, "results": results})

@app.route("/api/posts", methods=["GET", "POST"])
def manage_posts():
    if request.method == "POST":
        data = request.get_json(force=True) or {}
        if not data.get("force") and data.get("status") != "draft":
            dup = find_duplicate_post(data.get("title"), data.get("description"), data.get("tags"))
            if dup:
                return jsonify({
                    "success": False,
                    "duplicate": True,
                    "existing_post": dup,
                    "error": f"⚠️ Warning: This video is already {dup['status']}!"
                }), 409
        post = database.create_post(data)
        if post.get("status") == "scheduled" and data.get("cloud_schedule", True):
            threading.Thread(target=publisher_engine.cloud_schedule_post, args=(post["id"],), daemon=True).start()
        return jsonify({"success": True, "post": post})
    else:
        status = request.args.get("status", "all")
        posts = database.get_all_posts(status_filter=status)
        return jsonify({"success": True, "posts": posts})

@app.route("/api/posts/<post_id>", methods=["GET", "PUT", "DELETE"])
def single_post(post_id):
    if request.method == "GET":
        post = database.get_post_by_id(post_id)
        if not post:
            return jsonify({"success": False, "error": "Post not found"}), 404
        return jsonify({"success": True, "post": post})

    elif request.method == "PUT":
        data = request.get_json(force=True) or {}
        post = database.update_post(post_id, data)
        if not post:
            return jsonify({"success": False, "error": "Post not found"}), 404
        if post.get("status") == "scheduled":
            threading.Thread(target=publisher_engine.sync_cloud_schedule_update, args=(post["id"],), daemon=True).start()
        return jsonify({"success": True, "post": post})

    elif request.method == "DELETE":
        database.delete_post(post_id)
        return jsonify({"success": True})

@app.route("/api/posts/<post_id>/publish-now", methods=["POST"])
def publish_now(post_id):
    success, res = publisher_engine.publish_post_now(post_id)
    if not success:
        return jsonify({"success": False, "error": res}), 400
    return jsonify({"success": True, "result": res})

@app.route("/api/posts/bulk", methods=["POST"])
def bulk_create_posts():
    import datetime
    data = request.get_json(force=True) or {}
    items = data.get("items") or []
    if not items:
        return jsonify({"success": False, "error": "No videos selected"}), 400

    platforms = data.get("platforms") or ["youtube", "facebook"]
    privacy = data.get("privacy", "public")
    publish_mode = data.get("publish_mode", "scheduled")
    interval_minutes = int(data.get("interval_minutes", 120))
    start_time_str = data.get("start_time", "")

    if start_time_str:
        try:
            start_dt = datetime.datetime.fromisoformat(start_time_str)
            start_epoch = int(start_dt.timestamp())
        except Exception:
            start_epoch = int(time.time()) + 300
    else:
        start_epoch = int(time.time()) + 300

    existing_posts = database.get_all_posts()
    force_upload = bool(data.get("force", False))
    skip_duplicates = bool(data.get("skip_duplicates", True))

    created_posts = []
    skipped_duplicates = []
    sched_idx = 0
    for item in items:
        vpath = item.get("video_path", "")
        title = (item.get("title") or Path(vpath).stem or "Untitled Video")[:100]
        desc = item.get("description") or ""
        tags = item.get("tags") or []
        thumb = item.get("thumbnail_path") or ""

        if not force_upload:
            dup = find_duplicate_post(title, desc, tags, existing_posts)
            if dup:
                if skip_duplicates:
                    skipped_duplicates.append({"title": title, "existing_post": dup})
                    continue
                else:
                    return jsonify({
                        "success": False,
                        "duplicate": True,
                        "existing_post": dup,
                        "error": f"⚠️ Warning: '{title}' is already {dup['status']}!"
                    }), 409

        if not thumb and vpath and os.path.exists(vpath):
            try:
                t_path, _ = publisher_engine.extract_frame_from_video(vpath, 1.0)
                if t_path:
                    thumb = t_path
            except Exception:
                pass

        if publish_mode == "now":
            post_status = "publishing"
            sched_epoch = None
            sched_time = ""
        else:
            post_status = "scheduled"
            sched_epoch = start_epoch + (sched_idx * interval_minutes * 60)
            sched_time = datetime.datetime.fromtimestamp(sched_epoch).strftime("%Y-%m-%dT%H:%M")
            sched_idx += 1

        post = database.create_post({
            "title": title,
            "description": desc,
            "tags": tags,
            "video_path": vpath,
            "thumbnail_path": thumb,
            "platforms": platforms,
            "privacy": privacy,
            "publish_mode": publish_mode,
            "scheduled_time": sched_time,
            "scheduled_epoch": sched_epoch,
            "status": post_status
        })
        created_posts.append(post)
        existing_posts.append(post)

        if publish_mode == "now":
            threading.Thread(target=publisher_engine.publish_post_now, args=(post["id"],), daemon=True).start()

    if len(created_posts) == 0 and len(skipped_duplicates) > 0:
        return jsonify({
            "success": False,
            "duplicate": True,
            "skipped_count": len(skipped_duplicates),
            "error": f"⚠️ All {len(skipped_duplicates)} selected video(s) are already uploaded or scheduled!"
        }), 409

    if publish_mode == "scheduled" and data.get("cloud_schedule", True) and created_posts:
        def _cloud_batch_worker(pids):
            for pid in pids:
                try:
                    publisher_engine.cloud_schedule_post(pid)
                except Exception as ex:
                    print(f"[!] Bulk cloud schedule error for {pid}: {ex}")
        threading.Thread(target=_cloud_batch_worker, args=([p["id"] for p in created_posts],), daemon=True).start()

    database.add_notification("success", "Bulk Upload Queued", f"Queued {len(created_posts)} video(s) for {', '.join(platforms)}")
    return jsonify({
        "success": True,
        "created_count": len(created_posts),
        "skipped_count": len(skipped_duplicates),
        "skipped_duplicates": skipped_duplicates,
        "posts": created_posts
    })

# ==========================================================
# MEDIA ASSETS & UPLOAD
# ==========================================================
@app.route("/api/media/library", methods=["GET"])
def media_library():
    filter_type = request.args.get("type", "all")
    assets = database.get_media_assets(filter_type=filter_type)
    return jsonify({"success": True, "assets": assets})

@app.route("/api/media/upload", methods=["POST"])
def upload_media_file():
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file uploaded"}), 400

    f = request.files["file"]
    if not f.filename:
        return jsonify({"success": False, "error": "Empty filename"}), 400

    ext = os.path.splitext(f.filename)[1].lower()
    is_image = ext in [".jpg", ".jpeg", ".png", ".webp"]
    target_dir = THUMB_DIR if is_image else UPLOAD_DIR
    target_name = f"{'thumb' if is_image else 'vid'}_{int(time.time())}_{uuid.uuid4().hex[:6]}{ext}"
    target_path = target_dir / target_name
    f.save(target_path)

    # Save to media_assets
    stat = target_path.stat()
    asset_id = database.add_media_asset({
        "name": f.filename,
        "file_path": str(target_path.resolve()),
        "file_type": "image" if is_image else "video",
        "size_mb": round(stat.st_size / (1024 * 1024), 2),
        "source": "upload"
    })

    return jsonify({
        "success": True,
        "id": asset_id,
        "filename": target_name,
        "path": str(target_path.resolve()),
        "url": f"/api/media/file/{target_name}",
        "type": "image" if is_image else "video"
    })

@app.route("/api/media/extract-frame", methods=["POST"])
def extract_video_frame():
    data = request.get_json(force=True) or {}
    video_path = data.get("video_path")
    timestamp_sec = float(data.get("timestamp_sec", 1.0))

    if not video_path:
        return jsonify({"success": False, "error": "No video_path provided"}), 400

    thumb_path, err = publisher_engine.extract_frame_from_video(video_path, timestamp_sec)
    if err:
        return jsonify({"success": False, "error": err}), 500

    filename = Path(thumb_path).name
    return jsonify({
        "success": True,
        "path": thumb_path,
        "filename": filename,
        "url": f"/api/media/file/{filename}"
    })

@app.route("/api/media/downloaded", methods=["GET"])
def list_downloaded_videos():
    target_dir = Path(config.get("download_dir", r"C:\Users\rajan\Downloads\Automation"))
    if not target_dir.exists():
        target_dir = Path.home() / "Downloads"

    videos = []
    valid_extensions = {".mp4", ".mkv", ".webm", ".mov", ".avi"}
    meta_by_path, meta_by_name = database.get_all_video_metadata_map()
    existing_posts = database.get_all_posts()

    try:
        for entry in os.scandir(target_dir):
            if entry.is_file():
                # Skip intermediate unmerged yt-dlp streams like .f787.mp4
                if re.search(r"\.f\d{2,4}\.(mp4|webm|m4a)$", entry.name, re.IGNORECASE):
                    continue
                ext = os.path.splitext(entry.name)[1].lower()
                if ext in valid_extensions:
                    stat = entry.stat()
                    full_path = str(Path(entry.path).resolve())
                    meta = meta_by_path.get(full_path) or meta_by_name.get(entry.name) or {}
                    clean_fallback_title = os.path.splitext(entry.name)[0].replace("_", " ").strip()
                    v_title = meta.get("title") or clean_fallback_title
                    v_desc = meta.get("description") or ""
                    v_tags = meta.get("tags") or []
                    dup = find_duplicate_post(v_title, v_desc, v_tags, existing_posts)
                    videos.append({
                        "name": entry.name,
                        "path": full_path,
                        "size_mb": round(stat.st_size / (1024 * 1024), 2),
                        "modified": int(stat.st_mtime),
                        "relative_url": f"/api/media/file/{entry.name}",
                        "title": v_title,
                        "description": v_desc,
                        "tags": v_tags,
                        "source_url": meta.get("source_url") or "",
                        "has_metadata": bool(meta),
                        "duplicate_post": dup
                    })
        videos.sort(key=lambda x: x["modified"], reverse=True)
    except Exception as e:
        print(f"[!] Error listing downloaded media: {e}")

    return jsonify({
        "success": True,
        "directory": str(target_dir.resolve()),
        "download_dir": str(target_dir.resolve()),
        "count": len(videos),
        "videos": videos
    })

@app.route("/api/media/downloaded/delete", methods=["POST"])
def delete_downloaded_video():
    data = request.get_json(force=True) or {}
    file_path = (data.get("path") or "").strip()
    file_name = (data.get("name") or "").strip()

    target_dir = Path(config.get("download_dir", r"C:\Users\rajan\Downloads\Automation")).resolve()
    if not target_dir.exists():
        target_dir = (Path.home() / "Downloads").resolve()

    cand = Path(file_path).resolve() if file_path else (target_dir / file_name).resolve()
    if cand.parent != target_dir:
        return jsonify({"success": False, "error": "Invalid file path"}), 400

    try:
        if cand.exists() and cand.is_file():
            cand.unlink()
        conn = database.get_connection()
        conn.execute("DELETE FROM video_metadata WHERE file_path = ? OR filename = ?", (str(cand), cand.name))
        conn.execute("DELETE FROM media_assets WHERE file_path = ?", (str(cand),))
        conn.commit()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ==========================================================
# ANALYTICS & NOTIFICATIONS
# ==========================================================
@app.route("/api/analytics", methods=["GET"])
def get_analytics():
    period = request.args.get("period", "30D")
    data = analytics_engine.get_analytics_data(period=period)
    return jsonify({"success": True, "data": data})

@app.route("/api/notifications", methods=["GET", "POST"])
def manage_notifications():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        action = data.get("action", "mark_read")
        if action == "clear":
            database.clear_all_notifications()
        else:
            database.mark_notifications_read()
        return jsonify({"success": True})
    else:
        limit = int(request.args.get("limit", 50))
        notifs = database.get_notifications(limit=limit)
        return jsonify({"success": True, "notifications": notifs})

# ==========================================================
# SETTINGS
# ==========================================================
@app.route("/api/settings", methods=["GET", "POST"])
def manage_settings():
    if request.method == "POST":
        data = request.get_json(force=True) or {}
        for k, v in data.items():
            database.set_setting(k, v)
        return jsonify({"success": True})
    else:
        platforms_data = publisher_engine.get_platforms_status()
        yt_stat = platforms_data.get("youtube", {})
        default_name = yt_stat.get("channel_title") or "Rajan Prasaila Yadav"
        avatar_val = yt_stat.get("avatar") or "RY"
        return jsonify({
            "success": True,
            "account": {
                "name": database.get_setting("account_name", default_name),
                "email": database.get_setting("account_email", "rajan@youtube.com"),
                "plan": "Pro Plan",
                "avatar": avatar_val
            },
            "platforms": platforms_data
        })

# ==========================================================
# EXTENSION API COMPATIBILITY
# ==========================================================
# ==========================================================
# EXTENSION API COMPATIBILITY & BULK DOWNLOAD ENGINE
# ==========================================================
FORMATS_CACHE = {}

@app.route("/api/sync-cookies", methods=["POST"])
def sync_cookies():
    try:
        data = request.get_json(force=True) or {}
        cookie_text = data.get("cookies", "")
        if cookie_text and len(cookie_text) > 20:
            with open(COOKIES_FILE, "w", encoding="utf-8") as f:
                f.write(cookie_text)
            # Also write to MediaGrabberPro server dir if exists
            mgp_cookie = ROOT_DIR / "MediaGrabberPro" / "server" / "cookies.txt"
            if mgp_cookie.parent.exists():
                with open(mgp_cookie, "w", encoding="utf-8") as f:
                    f.write(cookie_text)
            print(f"[*] Successfully synced {len(cookie_text)} bytes of browser cookies")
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

    if url in FORMATS_CACHE:
        return jsonify(FORMATS_CACHE[url])

    try:
        node_path = r"C:\Program Files\nodejs\node.exe"
        ydl_opts = {
            "skip_download": True,
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "socket_timeout": 10,
            "js_runtimes": {
                "node": {"path": node_path} if os.path.exists(node_path) else {}
            }
        }
        if COOKIES_FILE.exists() and COOKIES_FILE.stat().st_size > 50:
            ydl_opts["cookiefile"] = str(COOKIES_FILE)

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        title = info.get("title", "Video")
        raw_formats = info.get("formats", [])
        
        seen_res = set()
        resolutions = []
        for f in raw_formats:
            h = f.get("height")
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

        resolutions.sort(key=lambda x: x["height"], reverse=True)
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
        return jsonify({
            "success": True,
            "title": "Video",
            "formats": [
                {"height": 1080, "label": "MP4 file, quality 1080p HD", "quality_tag": "1080p"},
                {"height": 720, "label": "MP4 file, quality 720p HD", "quality_tag": "720p"},
                {"height": 480, "label": "MP4 file, quality 480p", "quality_tag": "480p"},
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
        for e in entries[:150]:
            if not e:
                continue
            vid_id = e.get("id") or ""
            vid_url = e.get("url") or (f"https://www.youtube.com/watch?v={vid_id}" if vid_id else "")
            
            dur_sec = e.get("duration")
            dur_str = "--:--"
            if dur_sec:
                m, s = divmod(int(dur_sec), 60)
                dur_str = f"{m:02d}:{s:02d}"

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

@app.route("/api/select-folder", methods=["POST"])
def select_folder():
    global config
    try:
        current = config.get("download_dir", r"C:\Users\rajan\Downloads\Automation")
        picker_script = str(BASE_DIR / "picker.py")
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
        save_config(config)
        return jsonify({"success": True, "config": config})
    return jsonify({"success": True, "config": config})

@app.route("/api/download", methods=["POST"])
def enqueue_download():
    data = request.get_json(force=True) or {}
    urls = data.get("urls")
    if urls is None:
        single_url = data.get("url")
        urls = [single_url] if single_url else []
    elif isinstance(urls, str):
        urls = [urls]

    quality = data.get("quality", config.get("default_quality", "best"))
    custom_dir = data.get("download_dir") or config.get("download_dir")
    download_playlist = data.get("download_playlist", False) or data.get("mode") == "playlist"

    # Auto-expand playlist URLs when requested or when a pure playlist URL is passed
    expanded_items = []
    for u in urls:
        u = u.strip()
        if not u:
            continue
        is_channel_tab = bool(re.search(r"youtube\.com/(@[^/]+|channel/[^/]+|c/[^/]+|user/[^/]+)(/(shorts|videos|streams))?/?(\?.*)?$", u))
        is_pure_pl = (("playlist?list=" in u or "/playlist/" in u) and not ("watch?v=" in u)) or is_channel_tab
        if download_playlist or is_pure_pl:
            try:
                node_path = r"C:\Program Files\nodejs\node.exe"
                ydl_opts = {
                    "extract_flat": True,
                    "skip_download": True,
                    "quiet": True,
                    "playlistend": 150,
                    "js_runtimes": {
                        "node": {"path": node_path} if os.path.exists(node_path) else {}
                    }
                }
                if COOKIES_FILE.exists() and COOKIES_FILE.stat().st_size > 50:
                    ydl_opts["cookiefile"] = str(COOKIES_FILE)
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    res = ydl.extract_info(u, download=False)
                entries = res.get("entries") or []
                for e in entries[:150]:
                    if not e: continue
                    vid_id = e.get("id") or ""
                    vid_url = e.get("url") or (f"https://www.youtube.com/watch?v={vid_id}" if vid_id else "")
                    if vid_url:
                        thumb = e.get("thumbnails", [{}])[-1].get("url") if e.get("thumbnails") else ""
                        expanded_items.append((vid_url, e.get("title") or "Video", thumb))
            except Exception as e:
                print(f"[!] Playlist auto-expansion error: {e}")
                expanded_items.append((u, "Playlist Video", ""))
        else:
            expanded_items.append((u, "Resolving video info...", ""))

    added_tasks = []
    for item in expanded_items:
        url, init_title, thumb = item
        task_id = f"task_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        with tasks_lock:
            tasks[task_id] = {
                "task_id": task_id,
                "url": url,
                "title": init_title,
                "quality": quality,
                "status": "queued",
                "progress_percent": 0,
                "speed": "--",
                "eta": "--",
                "thumbnail": thumb,
                "filename": "",
                "created_at": time.time(),
                "custom_dir": custom_dir,
                "error": None
            }
        download_queue.put((task_id, url, quality, custom_dir))
        added_tasks.append(task_id)

    return jsonify({"success": True, "task_ids": added_tasks, "queued_count": len(added_tasks)})

@app.route("/api/queue", methods=["GET"])
def get_queue():
    priority = {"downloading": 0, "processing": 1, "starting": 2, "queued": 3, "paused": 4, "completed": 5, "cancelled": 6, "failed": 7}
    with tasks_lock:
        task_list = sorted(
            list(tasks.values()),
            key=lambda x: (priority.get(x.get("status", "queued"), 9), -x.get("created_at", 0))
        )
    return jsonify({"success": True, "tasks": task_list})

@app.route("/api/clear-completed", methods=["POST"])
def clear_completed():
    global tasks
    with tasks_lock:
        tasks = {
            k: v for k, v in tasks.items()
            if v["status"] in ["queued", "starting", "downloading", "processing", "paused"]
        }
    return jsonify({"success": True})

@app.route("/api/task/<task_id>/cancel", methods=["POST"])
def cancel_single_task(task_id):
    with tasks_lock:
        t = tasks.get(task_id)
        if not t:
            return jsonify({"success": False, "error": "Task not found"}), 404
        t["cancelled"] = True
        t["paused"] = False
        if t["status"] in ["queued", "paused", "starting", "downloading"]:
            t["status"] = "cancelled"
            t["speed"] = "--"
            t["eta"] = "Cancelled"
    return jsonify({"success": True})

@app.route("/api/task/<task_id>/pause", methods=["POST"])
def pause_single_task(task_id):
    with tasks_lock:
        t = tasks.get(task_id)
        if not t:
            return jsonify({"success": False, "error": "Task not found"}), 404
        t["paused"] = True
        t["cancelled"] = False
        if t["status"] in ["queued", "starting", "downloading"]:
            t["status"] = "paused"
            t["speed"] = "--"
            t["eta"] = "Paused"
    return jsonify({"success": True})

@app.route("/api/task/<task_id>/resume", methods=["POST"])
def resume_single_task(task_id):
    with tasks_lock:
        t = tasks.get(task_id)
        if not t:
            return jsonify({"success": False, "error": "Task not found"}), 404
        t["paused"] = False
        t["cancelled"] = False
        t["error"] = None
        t["status"] = "queued"
        t["eta"] = "--"
        url = t["url"]
        quality = t.get("quality", "best")
        custom_dir = t.get("custom_dir")
    download_queue.put((task_id, url, quality, custom_dir))
    return jsonify({"success": True})

@app.route("/api/task/<task_id>/delete", methods=["POST"])
@app.route("/api/task/<task_id>", methods=["DELETE"])
def delete_single_task(task_id):
    with tasks_lock:
        t = tasks.get(task_id)
        if t:
            t["cancelled"] = True
            del tasks[task_id]
    return jsonify({"success": True})

@app.route("/api/queue/cancel-all", methods=["POST"])
def cancel_all_tasks():
    drain_download_queue()
    with tasks_lock:
        for t in tasks.values():
            if t["status"] in ["queued", "starting", "downloading", "processing", "paused"]:
                t["cancelled"] = True
                t["paused"] = False
                t["status"] = "cancelled"
                t["speed"] = "--"
                t["eta"] = "Cancelled"
    return jsonify({"success": True})

@app.route("/api/queue/pause-all", methods=["POST"])
def pause_all_tasks():
    drain_download_queue()
    with tasks_lock:
        for t in tasks.values():
            if t["status"] in ["queued", "starting", "downloading"]:
                t["paused"] = True
                t["cancelled"] = False
                t["status"] = "paused"
                t["speed"] = "--"
                t["eta"] = "Paused"
    return jsonify({"success": True})

@app.route("/api/queue/resume-all", methods=["POST"])
def resume_all_tasks():
    to_requeue = []
    with tasks_lock:
        for tid, t in tasks.items():
            if t["status"] in ["paused", "cancelled", "failed"]:
                t["paused"] = False
                t["cancelled"] = False
                t["error"] = None
                t["status"] = "queued"
                t["eta"] = "--"
                to_requeue.append((tid, t["url"], t.get("quality", "best"), t.get("custom_dir")))
    for item in to_requeue:
        download_queue.put(item)
    return jsonify({"success": True, "resumed_count": len(to_requeue)})

@app.route("/api/queue/delete-all", methods=["POST"])
def delete_all_tasks():
    global tasks
    drain_download_queue()
    with tasks_lock:
        for t in tasks.values():
            t["cancelled"] = True
        tasks = {}
    return jsonify({"success": True})

@app.route("/api/fs/browse", methods=["GET", "POST"])
def fs_browse():
    data = request.get_json(silent=True) or {}
    req_path = request.args.get("path") or data.get("path") or config.get("download_dir") or str(Path.home() / "Downloads")
    p = Path(req_path)
    if not p.exists() or not p.is_dir():
        p = Path.home() / "Downloads"

    subfolders = []
    try:
        for entry in os.scandir(p):
            if entry.is_dir():
                subfolders.append(entry.name)
    except Exception:
        pass

    parent = str(p.parent) if p.parent != p else None
    return jsonify({
        "success": True,
        "current_path": str(p),
        "parent": parent,
        "subfolders": sorted(subfolders)
    })

if __name__ == "__main__":
    PORT = 8765
    publisher_engine.start_scheduler()
    print("=" * 60)
    print("   🎬 MediaStudio Pro - Unified Server Engine v2.0")
    print("=" * 60)
    print(f"[*] Server running on : http://127.0.0.1:{PORT}")
    print(f"[*] Output directory  : {config.get('download_dir')}")
    print(f"[*] Engine ready      : yt-dlp + ffmpeg + sqlite + OAuth")
    print("=" * 60)
    app.run(host="127.0.0.1", port=PORT, threaded=True)
