# ==========================================================
# MediaStudio Pro - Unified Database Engine
# SQLite + JSON sync with Thread Safety & Real Media Seeding
# ==========================================================

import sqlite3
import json
import time
import uuid
import os
import threading
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
DB_FILE = BASE_DIR / "mediastudio.db"
SCHEMA_FILE = BASE_DIR / "schema.sql"
JSON_BACKUP_FILE = BASE_DIR / "posts_db.json"

_local = threading.local()

def get_connection():
    if not hasattr(_local, "conn") or _local.conn is None:
        _local.conn = sqlite3.connect(str(DB_FILE), check_same_thread=False)
        _local.conn.row_factory = sqlite3.Row
    return _local.conn

def init_db():
    conn = get_connection()
    with open(SCHEMA_FILE, "r", encoding="utf-8") as f:
        schema = f.read()
    conn.executescript(schema)
    conn.commit()
    seed_if_empty()

# ==========================================================
# POSTS CRUD
# ==========================================================
def get_all_posts(status_filter=None):
    conn = get_connection()
    if status_filter and status_filter != "all":
        cursor = conn.execute("SELECT * FROM posts WHERE status = ? ORDER BY created_at DESC", (status_filter,))
    else:
        cursor = conn.execute("SELECT * FROM posts ORDER BY created_at DESC")
    
    rows = cursor.fetchall()
    posts = []
    for r in rows:
        posts.append(_row_to_post(r))
    return posts

def get_post_by_id(post_id):
    conn = get_connection()
    cursor = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,))
    row = cursor.fetchone()
    return _row_to_post(row) if row else None

def create_post(data):
    conn = get_connection()
    post_id = data.get("id") or f"post_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    now = int(time.time())

    title = (data.get("title") or "Untitled Post").strip()
    description = (data.get("description") or "").strip()
    tags = json.dumps(data.get("tags") or [])
    video_path = (data.get("video_path") or "").strip()
    thumbnail_path = (data.get("thumbnail_path") or "").strip()
    platforms = json.dumps(data.get("platforms") or ["youtube", "facebook"])
    privacy = data.get("privacy", "public")
    
    # Scheduling calculation
    scheduled_time = data.get("scheduled_time") or data.get("scheduled_at") or ""
    scheduled_epoch = None
    if scheduled_time:
        try:
            import datetime
            clean_time = str(scheduled_time).replace("Z", "")
            dt = datetime.datetime.fromisoformat(clean_time)
            scheduled_epoch = int(dt.timestamp())
        except Exception:
            pass

    publish_mode = data.get("publish_mode") or ("scheduled" if scheduled_epoch else "instant")
    status = data.get("status") or ("scheduled" if scheduled_epoch else "draft")
    results = json.dumps(data.get("results") or {
        "youtube": {"status": "pending", "id": None, "url": None, "error": None},
        "facebook": {"status": "pending", "id": None, "url": None, "error": None},
        "instagram": {"status": "pending", "id": None, "url": None, "error": None}
    })

    conn.execute("""
        INSERT INTO posts (
            id, title, description, tags, video_path, thumbnail_path,
            platforms, privacy, publish_mode, scheduled_time, scheduled_epoch,
            status, results, created_at, updated_at, published_at, last_error
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        post_id, title, description, tags, video_path, thumbnail_path,
        platforms, privacy, publish_mode, scheduled_time, scheduled_epoch,
        status, results, now, now, data.get("published_at"), data.get("last_error", "")
    ))
    conn.commit()

    # Log notification
    add_notification(
        ntype="info" if status == "draft" else "success",
        title="Post Scheduled" if status == "scheduled" else "Draft Saved",
        message=f'"{title}" is now {status} for {", ".join(json.loads(platforms))}.'
    )

    sync_posts_to_json()
    return get_post_by_id(post_id)

def update_post(post_id, data):
    conn = get_connection()
    post = get_post_by_id(post_id)
    if not post:
        return None

    now = int(time.time())
    title = data.get("title", post["title"])
    description = data.get("description", post["description"])
    tags = json.dumps(data.get("tags")) if "tags" in data else json.dumps(post["tags"])
    video_path = data.get("video_path", post["video_path"])
    thumbnail_path = data.get("thumbnail_path", post["thumbnail_path"])
    platforms = json.dumps(data.get("platforms")) if "platforms" in data else json.dumps(post["platforms"])
    privacy = data.get("privacy", post["privacy"])
    publish_mode = data.get("publish_mode", post["publish_mode"])
    status = data.get("status", post["status"])
    results = json.dumps(data.get("results")) if "results" in data else json.dumps(post["results"])
    last_error = data.get("last_error", post["last_error"])
    published_at = data.get("published_at", post.get("published_at"))

    scheduled_time = data.get("scheduled_time") or data.get("scheduled_at") or post.get("scheduled_time", "")
    scheduled_epoch = post.get("scheduled_epoch")
    if "scheduled_time" in data or "scheduled_at" in data:
        if scheduled_time:
            try:
                import datetime
                clean_time = str(scheduled_time).replace("Z", "")
                dt = datetime.datetime.fromisoformat(clean_time)
                scheduled_epoch = int(dt.timestamp())
                if status == "draft":
                    status = "scheduled"
            except Exception:
                pass
        else:
            scheduled_epoch = None

    conn.execute("""
        UPDATE posts SET
            title = ?, description = ?, tags = ?, video_path = ?, thumbnail_path = ?,
            platforms = ?, privacy = ?, publish_mode = ?, scheduled_time = ?, scheduled_epoch = ?,
            status = ?, results = ?, updated_at = ?, published_at = ?, last_error = ?
        WHERE id = ?
    """, (
        title, description, tags, video_path, thumbnail_path,
        platforms, privacy, publish_mode, scheduled_time, scheduled_epoch,
        status, results, now, published_at, last_error, post_id
    ))
    conn.commit()
    sync_posts_to_json()
    return get_post_by_id(post_id)

def delete_post(post_id):
    conn = get_connection()
    conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    sync_posts_to_json()
    return True

def _row_to_post(row):
    d = dict(row)
    try:
        d["tags"] = json.loads(d["tags"]) if d.get("tags") else []
    except Exception:
        d["tags"] = []
    try:
        d["platforms"] = json.loads(d["platforms"]) if d.get("platforms") else ["youtube", "facebook"]
    except Exception:
        d["platforms"] = ["youtube", "facebook"]
    try:
        d["results"] = json.loads(d["results"]) if d.get("results") else {}
    except Exception:
        d["results"] = {}
    return d

def sync_posts_to_json():
    try:
        posts = get_all_posts()
        with open(JSON_BACKUP_FILE, "w", encoding="utf-8") as f:
            json.dump(posts, f, indent=2)
    except Exception as e:
        print(f"[!] Warning: sync_posts_to_json error: {e}")

# ==========================================================
# MEDIA ASSETS
# ==========================================================
def get_media_assets(filter_type="all"):
    conn = get_connection()
    if filter_type == "videos":
        cursor = conn.execute("SELECT * FROM media_assets WHERE file_type = 'video' ORDER BY created_at DESC")
    elif filter_type == "images":
        cursor = conn.execute("SELECT * FROM media_assets WHERE file_type = 'image' ORDER BY created_at DESC")
    else:
        cursor = conn.execute("SELECT * FROM media_assets ORDER BY created_at DESC")
    return [dict(r) for r in cursor.fetchall()]

def add_media_asset(data):
    conn = get_connection()
    asset_id = data.get("id") or f"asset_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    now = int(time.time())

    conn.execute("""
        INSERT OR REPLACE INTO media_assets (
            id, name, file_path, file_type, size_mb, duration, resolution,
            thumbnail_path, source, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        asset_id,
        data.get("name", "Media File"),
        data.get("file_path", ""),
        data.get("file_type", "video"),
        data.get("size_mb", 0.0),
        data.get("duration", "00:30"),
        data.get("resolution", "1080x1920"),
        data.get("thumbnail_path", ""),
        data.get("source", "download"),
        now
    ))
    conn.commit()
    return asset_id

def delete_media_asset(asset_id):
    conn = get_connection()
    conn.execute("DELETE FROM media_assets WHERE id = ?", (asset_id,))
    conn.commit()
    return True

# ==========================================================
# VIDEO METADATA (AUTO-CAPTURED TITLE, DESC, TAGS)
# ==========================================================
def save_video_metadata(file_path, filename, title="", description="", tags=None, source_url="", thumbnail_url="", duration=""):
    conn = get_connection()
    now = int(time.time())
    tags_json = json.dumps(tags if isinstance(tags, list) else [])
    conn.execute("""
        INSERT OR REPLACE INTO video_metadata (
            file_path, filename, title, description, tags, source_url, thumbnail_url, duration, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        str(file_path),
        str(filename),
        str(title or ""),
        str(description or ""),
        tags_json,
        str(source_url or ""),
        str(thumbnail_url or ""),
        str(duration or ""),
        now
    ))
    conn.commit()
    return True

def get_all_video_metadata_map():
    conn = get_connection()
    try:
        cursor = conn.execute("SELECT * FROM video_metadata")
        by_path = {}
        by_name = {}
        for r in cursor.fetchall():
            d = dict(r)
            try:
                d["tags"] = json.loads(d["tags"]) if d.get("tags") else []
            except Exception:
                d["tags"] = []
            by_path[d["file_path"]] = d
            by_name[d["filename"]] = d
        return by_path, by_name
    except Exception:
        return {}, {}

# ==========================================================
# NOTIFICATIONS
# ==========================================================
def get_notifications(limit=50):
    conn = get_connection()
    cursor = conn.execute("SELECT * FROM notifications ORDER BY created_at DESC LIMIT ?", (limit,))
    return [dict(r) for r in cursor.fetchall()]

def add_notification(ntype, title, message, link=""):
    conn = get_connection()
    nid = f"notif_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    conn.execute("""
        INSERT INTO notifications (id, type, title, message, link, is_read, created_at)
        VALUES (?, ?, ?, ?, ?, 0, ?)
    """, (nid, ntype, title, message, link, int(time.time())))
    conn.commit()
    return nid

def mark_notifications_read():
    conn = get_connection()
    conn.execute("UPDATE notifications SET is_read = 1")
    conn.commit()
    return True

def clear_all_notifications():
    conn = get_connection()
    conn.execute("DELETE FROM notifications")
    conn.commit()
    return True

# ==========================================================
# SETTINGS
# ==========================================================
def get_setting(key, default=None):
    conn = get_connection()
    cursor = conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = cursor.fetchone()
    return row["value"] if row else default

def set_setting(key, value):
    conn = get_connection()
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()

# ==========================================================
# SEEDING REAL DATA
# ==========================================================
def seed_if_empty():
    conn = get_connection()
    posts_count = conn.execute("SELECT COUNT(*) as count FROM posts").fetchone()["count"]
    
    # 1. Scan downloaded videos from local folders
    dl_dir = Path(r"C:\Users\rajan\Downloads\Automation")
    if not dl_dir.exists():
        dl_dir = Path.home() / "Downloads" / "Video"

    discovered_videos = []
    if dl_dir.exists():
        for entry in os.scandir(dl_dir):
            if entry.is_file() and os.path.splitext(entry.name)[1].lower() in [".mp4", ".mkv", ".webm", ".mov"]:
                stat = entry.stat()
                discovered_videos.append({
                    "name": entry.name,
                    "path": str(Path(entry.path).resolve()),
                    "size_mb": round(stat.st_size / (1024 * 1024), 2),
                    "created_at": int(stat.st_mtime)
                })

    # Also check root for reel_shukracharya_sanjeevani.mp4
    shukra_file = ROOT_DIR / "reel_shukracharya_sanjeevani.mp4"
    if shukra_file.exists():
        stat = shukra_file.stat()
        discovered_videos.append({
            "name": shukra_file.name,
            "path": str(shukra_file.resolve()),
            "size_mb": round(stat.st_size / (1024 * 1024), 2),
            "created_at": int(stat.st_mtime)
        })

    # Populate media assets if table is empty
    media_count = conn.execute("SELECT COUNT(*) as count FROM media_assets").fetchone()["count"]
    if media_count == 0:
        for idx, v in enumerate(discovered_videos):
            add_media_asset({
                "id": f"asset_seed_{idx+1}",
                "name": v["name"],
                "file_path": v["path"],
                "file_type": "video",
                "size_mb": v["size_mb"],
                "duration": "00:45",
                "resolution": "1080x1920",
                "source": "download"
            })

    # Populate initial real posts if empty
    if posts_count == 0 and discovered_videos:
        import datetime
        now = int(time.time())

        # Post 1: Scheduled for Tomorrow 9am
        tomorrow = datetime.datetime.now() + datetime.timedelta(days=1)
        tomorrow_9am = tomorrow.replace(hour=9, minute=0, second=0, microsecond=0)
        v1 = discovered_videos[0]
        create_post({
            "title": v1["name"].replace(".mp4", "").replace("_", " "),
            "description": f"Must watch highlight from {v1['name']}! Follow for more daily cinematic shorts. #shorts #reels #viral #trending",
            "tags": ["shorts", "reels", "viral", "trending", "cinema"],
            "video_path": v1["path"],
            "platforms": ["youtube", "facebook"],
            "status": "scheduled",
            "scheduled_time": tomorrow_9am.isoformat(),
            "publish_mode": "scheduled"
        })

        # Post 2: Published / Highlight post
        if len(discovered_videos) > 1:
            v2 = discovered_videos[1]
            create_post({
                "title": v2["name"].replace(".mp4", "").replace("_", " "),
                "description": "Special feature video clip. Like and subscribe! #clips #video #youtube #reels",
                "tags": ["clips", "entertainment", "reels"],
                "video_path": v2["path"],
                "platforms": ["youtube", "facebook"],
                "status": "published",
                "published_at": now - 3600 * 24,
                "publish_mode": "instant",
                "results": {
                    "youtube": {"status": "published", "id": "demo_yt_1", "url": "https://youtu.be/WOoDPcg7WOs", "error": None},
                    "facebook": {"status": "published", "id": "demo_fb_1", "url": "https://facebook.com", "error": None}
                }
            })

    # Populate notifications if empty
    notif_count = conn.execute("SELECT COUNT(*) as count FROM notifications").fetchone()["count"]
    if notif_count == 0:
        add_notification("success", "MediaStudio Pro Initialized", "Your social media publishing engine is ready and connected.", "#")
        add_notification("info", "MediaGrabber Synced", f"Discovered {len(discovered_videos)} local video clips in download folders.", "#")
        add_notification("warning", "Facebook Token Notice", "Facebook token requires refresh; YouTube Data API v3 is fully authorized.", "#")

# Auto-initialize database schema on import
init_db()
