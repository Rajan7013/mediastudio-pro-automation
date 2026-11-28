import os
import sys
import json
import time
import uuid
import datetime
import threading
import subprocess
from pathlib import Path
import requests
from dotenv import load_dotenv

# Root clipping directory where .env and tokens reside
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# Google / YouTube API Imports
try:
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    YOUTUBE_AVAILABLE = True
except ImportError:
    YOUTUBE_AVAILABLE = False

# Database path
DATA_DIR = Path(__file__).resolve().parent
POSTS_DB_FILE = DATA_DIR / "posts_db.json"
THUMBNAILS_DIR = DATA_DIR / "thumbnails"
THUMBNAILS_DIR.mkdir(parents=True, exist_ok=True)

# Credentials & Config
YOUTUBE_TOKEN_FILE = PROJECT_ROOT / "youtube_token.json"
YOUTUBE_SECRETS_FILE = PROJECT_ROOT / os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secret_youtube.json")
YOUTUBE_SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]

FB_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID", "").strip()
FB_PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN", "").strip()
GRAPH_API_VERSION = "v21.0"
BASE_GRAPH_URL = f"https://graph.facebook.com/{GRAPH_API_VERSION}"

db_lock = threading.Lock()

# ==============================================================
# DATABASE CRUD (JSON STORE)
# ==============================================================
def load_posts():
    with db_lock:
        if not POSTS_DB_FILE.exists():
            return []
        try:
            with open(POSTS_DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[DB] Error loading posts_db.json: {e}")
            return []

def save_posts(posts):
    with db_lock:
        try:
            with open(POSTS_DB_FILE, "w", encoding="utf-8") as f:
                json.dump(posts, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[DB] Error saving posts_db.json: {e}")

def get_all_posts(status_filter=None):
    posts = load_posts()
    if status_filter:
        posts = [p for p in posts if p.get("status") == status_filter]
    # Return sorted by scheduled_epoch or created_at descending
    return sorted(posts, key=lambda x: x.get("scheduled_epoch") or x.get("created_at", 0), reverse=True)

def get_post_by_id(post_id):
    posts = load_posts()
    for p in posts:
        if p.get("id") == post_id:
            return p
    return None

def create_post(data):
    posts = load_posts()
    post_id = f"post_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    
    # Calculate scheduled_epoch if scheduled_time or scheduled_at is given
    scheduled_epoch = None
    scheduled_time = data.get("scheduled_time") or data.get("scheduled_at")
    if scheduled_time:
        try:
            # Supports "2026-11-29T18:00" or with seconds
            clean_time = str(scheduled_time).replace("Z", "")
            dt = datetime.datetime.fromisoformat(clean_time)
            scheduled_epoch = int(dt.timestamp())
        except Exception:
            pass

    post = {
        "id": post_id,
        "title": (data.get("title") or "Untitled Post").strip(),
        "description": data.get("description", "").strip(),
        "tags": data.get("tags") or [],
        "video_path": data.get("video_path", "").strip(),
        "thumbnail_path": data.get("thumbnail_path", "").strip(),
        "platforms": data.get("platforms") or ["youtube", "facebook"],
        "privacy": data.get("privacy", "public"),
        "publish_mode": data.get("publish_mode", "scheduled" if scheduled_epoch else "instant"),
        "scheduled_time": scheduled_time,
        "scheduled_epoch": scheduled_epoch,
        "status": data.get("status", "scheduled" if scheduled_epoch else "draft"),
        "results": {
            "youtube": {"status": "pending", "id": None, "url": None, "error": None},
            "facebook": {"status": "pending", "id": None, "url": None, "error": None}
        },
        "created_at": int(time.time()),
        "updated_at": int(time.time())
    }

    posts.insert(0, post)
    save_posts(posts)
    return post

def update_post(post_id, data):
    posts = load_posts()
    for i, p in enumerate(posts):
        if p.get("id") == post_id:
            # Update fields
            for key in ["title", "description", "tags", "video_path", "thumbnail_path", "platforms", "privacy", "publish_mode", "status"]:
                if key in data:
                    p[key] = data[key]
            
            sched_val = data.get("scheduled_time") or data.get("scheduled_at")
            if "scheduled_time" in data or "scheduled_at" in data:
                p["scheduled_time"] = sched_val
                if sched_val:
                    try:
                        clean_time = str(sched_val).replace("Z", "")
                        dt = datetime.datetime.fromisoformat(clean_time)
                        p["scheduled_epoch"] = int(dt.timestamp())
                        if p["status"] == "draft":
                            p["status"] = "scheduled"
                    except Exception:
                        pass
                else:
                    p["scheduled_epoch"] = None

            p["updated_at"] = int(time.time())
            posts[i] = p
            save_posts(posts)
            return p
    return None

def delete_post(post_id):
    posts = load_posts()
    initial_len = len(posts)
    posts = [p for p in posts if p.get("id") != post_id]
    if len(posts) < initial_len:
        save_posts(posts)
        return True
    return False

# ==============================================================
# THUMBNAIL FRAME EXTRACTOR (FFMPEG)
# ==============================================================
def extract_frame_from_video(video_path, timestamp_sec=1.0):
    if not os.path.exists(video_path):
        return None, "Video file not found"

    thumb_id = f"thumb_{int(time.time())}_{uuid.uuid4().hex[:6]}.jpg"
    thumb_path = THUMBNAILS_DIR / thumb_id

    cmd = [
        "ffmpeg", "-y",
        "-ss", str(timestamp_sec),
        "-i", video_path,
        "-vframes", "1",
        "-q:v", "2",
        str(thumb_path)
    ]
    try:
        subprocess.run(cmd, capture_output=True, check=True)
        if thumb_path.exists() and thumb_path.stat().st_size > 0:
            return str(thumb_path), None
        return None, "FFmpeg produced empty frame"
    except Exception as e:
        return None, f"FFmpeg error: {e}"

# ==============================================================
# PLATFORM STATUS CHECKER
# ==============================================================
def get_platforms_status():
    status = {
        "youtube": {
            "connected": False,
            "channel_title": None,
            "channel_id": None,
            "subscribers": 0,
            "avatar": None,
            "error": None
        },
        "facebook": {
            "connected": False,
            "page_name": None,
            "page_id": FB_PAGE_ID,
            "picture": None,
            "error": None
        }
    }

    # 1. YouTube Status
    if YOUTUBE_AVAILABLE and YOUTUBE_TOKEN_FILE.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(YOUTUBE_TOKEN_FILE), YOUTUBE_SCOPES)
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
                with open(YOUTUBE_TOKEN_FILE, "w") as token:
                    token.write(creds.to_json())
            
            yt = build("youtube", "v3", credentials=creds)
            ch_res = yt.channels().list(part="snippet,statistics", mine=True).execute()
            if ch_res.get("items"):
                ch = ch_res["items"][0]
                status["youtube"]["connected"] = True
                status["youtube"]["channel_title"] = ch["snippet"]["title"]
                status["youtube"]["channel_id"] = ch["id"]
                status["youtube"]["subscribers"] = int(ch["statistics"].get("subscriberCount", 0))
                status["youtube"]["avatar"] = ch["snippet"].get("thumbnails", {}).get("default", {}).get("url")
            else:
                status["youtube"]["error"] = "No channel found on this Google account"
        except Exception as e:
            status["youtube"]["error"] = str(e)
    else:
        status["youtube"]["error"] = "youtube_token.json not found"

    # 2. Facebook Status
    if FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN:
        try:
            url = f"{BASE_GRAPH_URL}/{FB_PAGE_ID}"
            res = requests.get(url, params={
                "fields": "id,name,picture{url}",
                "access_token": FB_PAGE_ACCESS_TOKEN
            }, timeout=6).json()
            if "id" in res:
                status["facebook"]["connected"] = True
                status["facebook"]["page_name"] = res.get("name", "Facebook Page")
                status["facebook"]["page_id"] = res.get("id")
                status["facebook"]["picture"] = res.get("picture", {}).get("data", {}).get("url")
            else:
                status["facebook"]["error"] = res.get("error", {}).get("message", "Invalid FB Token")
        except Exception as e:
            status["facebook"]["error"] = str(e)
    else:
        status["facebook"]["error"] = "FACEBOOK_PAGE_ID or ACCESS_TOKEN missing in .env"

    return status

# ==============================================================
# PUBLISHING EXECUTORS (YOUTUBE & FACEBOOK)
# ==============================================================
def execute_youtube_upload(post):
    if not YOUTUBE_AVAILABLE:
        return {"success": False, "error": "Google API client not installed"}
    if not YOUTUBE_TOKEN_FILE.exists():
        return {"success": False, "error": "YouTube credentials not connected (token missing)"}

    video_path = post.get("video_path")
    if not video_path or not os.path.exists(video_path):
        return {"success": False, "error": f"Video file not found: {video_path}"}

    try:
        creds = Credentials.from_authorized_user_file(str(YOUTUBE_TOKEN_FILE), YOUTUBE_SCOPES)
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(YOUTUBE_TOKEN_FILE, "w") as token:
                token.write(creds.to_json())

        youtube = build("youtube", "v3", credentials=creds)

        # Build payload
        title = (post.get("title") or "Video")[:100]
        description = post.get("description", "")
        tags = [t.strip().lstrip("#") for t in (post.get("tags") or []) if t.strip()]

        privacy_status = post.get("privacy", "public").lower()
        publish_at = None

        if post.get("publish_mode") == "scheduled" and post.get("scheduled_epoch"):
            # YouTube API requires RFC 3339 / ISO format in UTC for publishAt
            # Scheduled videos MUST be marked private first
            dt_utc = datetime.datetime.fromtimestamp(post["scheduled_epoch"], tz=datetime.timezone.utc)
            publish_at = dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
            privacy_status = "private"

        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags,
                "categoryId": "22",  # People & Blogs
            },
            "status": {
                "privacyStatus": privacy_status,
                "selfDeclaredMadeForKids": False
            }
        }
        if publish_at:
            body["status"]["publishAt"] = publish_at

        media = MediaFileUpload(video_path, chunksize=1024*1024*4, resumable=True, mimetype="video/mp4")
        req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

        resp = None
        while resp is None:
            status, resp = req.next_chunk()

        video_id = resp.get("id")
        video_url = f"https://youtu.be/{video_id}"

        # Upload thumbnail if provided
        thumb_path = post.get("thumbnail_path")
        if thumb_path and os.path.exists(thumb_path) and video_id:
            try:
                youtube.thumbnails().set(
                    videoId=video_id,
                    media_body=MediaFileUpload(thumb_path, mimetype="image/jpeg")
                ).execute()
                print(f"[YouTube] Custom thumbnail set for video {video_id}")
            except Exception as te:
                print(f"[YouTube] Thumbnail upload notice: {te}")

        return {
            "success": True,
            "id": video_id,
            "url": video_url,
            "scheduled_at": publish_at
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def execute_facebook_upload(post):
    if not FB_PAGE_ID or not FB_PAGE_ACCESS_TOKEN:
        return {"success": False, "error": "Facebook credentials not configured in .env"}

    video_path = post.get("video_path")
    if not video_path or not os.path.exists(video_path):
        return {"success": False, "error": f"Video file not found: {video_path}"}

    file_size = os.path.getsize(video_path)
    title = post.get("title", "")
    description = post.get("description", "")
    caption = f"{title}\n\n{description}".strip()

    try:
        # Stage 1: Initialize Upload Session
        init_url = f"{BASE_GRAPH_URL}/{FB_PAGE_ID}/video_reels"
        init_res = requests.post(init_url, data={
            "upload_phase": "start",
            "access_token": FB_PAGE_ACCESS_TOKEN
        }, timeout=15).json()

        if "video_id" not in init_res or "upload_url" not in init_res:
            return {"success": False, "error": f"Init failed: {init_res}"}

        video_id = init_res["video_id"]
        upload_url = init_res["upload_url"]

        # Stage 2: Transfer Video Binary
        with open(video_path, "rb") as f:
            headers = {
                "Authorization": f"OAuth {FB_PAGE_ACCESS_TOKEN}",
                "offset": "0",
                "file_size": str(file_size)
            }
            upload_res = requests.post(upload_url, headers=headers, data=f, timeout=120).json()

        if not upload_res.get("success", False):
            return {"success": False, "error": f"Binary upload failed: {upload_res}"}

        # Stage 3: Publish Reel
        publish_url = f"{BASE_GRAPH_URL}/{FB_PAGE_ID}/video_reels"
        publish_payload = {
            "upload_phase": "finish",
            "access_token": FB_PAGE_ACCESS_TOKEN,
            "video_id": video_id,
            "description": caption
        }

        # Handle Facebook scheduled publish
        if post.get("publish_mode") == "scheduled" and post.get("scheduled_epoch"):
            # Facebook requires scheduled_publish_time between 20 minutes and 75 days in future
            publish_payload["video_state"] = "SCHEDULED"
            publish_payload["scheduled_publish_time"] = post["scheduled_epoch"]
        else:
            publish_payload["video_state"] = "PUBLISHED"

        publish_res = requests.post(publish_url, data=publish_payload, timeout=30).json()

        if publish_res.get("success", False):
            fb_url = f"https://www.facebook.com/reel/{video_id}"
            return {
                "success": True,
                "id": video_id,
                "url": fb_url,
                "scheduled": publish_payload.get("video_state") == "SCHEDULED"
            }
        else:
            return {"success": False, "error": f"Publish finish failed: {publish_res}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def publish_post_now(post_id):
    post = get_post_by_id(post_id)
    if not post:
        return False, "Post not found"

    update_post(post_id, {"status": "publishing"})

    platforms = post.get("platforms", [])
    results = post.get("results", {})
    all_success = True
    any_success = False

    # 1. YouTube Upload
    if "youtube" in platforms:
        yt_res = execute_youtube_upload(post)
        if yt_res.get("success"):
            results["youtube"] = {
                "status": "published" if post.get("publish_mode") != "scheduled" else "scheduled",
                "id": yt_res.get("id"),
                "url": yt_res.get("url"),
                "error": None
            }
            any_success = True
        else:
            results["youtube"] = {
                "status": "failed",
                "id": None,
                "url": None,
                "error": yt_res.get("error")
            }
            all_success = False

    # 2. Facebook Upload
    if "facebook" in platforms:
        fb_res = execute_facebook_upload(post)
        if fb_res.get("success"):
            results["facebook"] = {
                "status": "published" if not fb_res.get("scheduled") else "scheduled",
                "id": fb_res.get("id"),
                "url": fb_res.get("url"),
                "error": None
            }
            any_success = True
        else:
            results["facebook"] = {
                "status": "failed",
                "id": None,
                "url": None,
                "error": fb_res.get("error")
            }
            all_success = False

    final_status = "published" if all_success else ("partially_published" if any_success else "failed")
    update_post(post_id, {
        "status": final_status,
        "results": results
    })
    return True, get_post_by_id(post_id)

# ==============================================================
# BACKGROUND AUTO-SCHEDULER THREAD
# ==============================================================
scheduler_running = False

def scheduler_worker():
    global scheduler_running
    while scheduler_running:
        try:
            now_epoch = int(time.time())
            posts = get_all_posts(status_filter="scheduled")
            for post in posts:
                # If scheduled_epoch is due (or within 30s)
                epoch = post.get("scheduled_epoch")
                if epoch and epoch <= now_epoch + 15:
                    print(f"\n[Scheduler] Auto-publishing due post '{post.get('title')}' (ID: {post.get('id')})...")
                    publish_post_now(post.get("id"))
        except Exception as e:
            print(f"[Scheduler] Error in scheduler loop: {e}")
        time.sleep(20)

def start_scheduler():
    global scheduler_running
    if not scheduler_running:
        scheduler_running = True
        t = threading.Thread(target=scheduler_worker, daemon=True, name="MediaPublisherScheduler")
        t.start()
        print("[*] MediaStudio Background Scheduler started.")
