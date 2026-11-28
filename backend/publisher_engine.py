# ==========================================================
# MediaStudio Pro - Publisher & Auto-Scheduler Engine
# YouTube Data API v3 + Facebook Graph API v21.0 + FFmpeg
# ==========================================================

import os
import sys
import json
import time
import datetime
import threading
import subprocess
import requests
from pathlib import Path

# Add root to sys.path so we can import db
BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from db import database

# Load environment variables
from dotenv import load_dotenv
load_dotenv(ROOT_DIR / ".env")

YOUTUBE_TOKEN_FILE = ROOT_DIR / "youtube_token.json"
YOUTUBE_CLIENT_SECRET_FILE = ROOT_DIR / "client_secret_youtube.json"

FB_ACCESS_TOKEN = (os.getenv("FB_ACCESS_TOKEN") or os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN") or "").strip()
FB_PAGE_ID = (os.getenv("FB_PAGE_ID") or os.getenv("FACEBOOK_PAGE_ID") or "").strip()

UPLOAD_DIR = BASE_DIR / "uploads"
THUMB_DIR = BASE_DIR / "thumbnails"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
THUMB_DIR.mkdir(parents=True, exist_ok=True)

# Google API Client Libraries
try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    YOUTUBE_AVAILABLE = True
except ImportError:
    YOUTUBE_AVAILABLE = False
    print("[!] Warning: google-api-python-client or google-auth not installed.")

# ==========================================================
# PLATFORMS STATUS & VERIFICATION
# ==========================================================
def get_platforms_status():
    status = {
        "youtube": {
            "connected": False,
            "channel_title": "33J5 Rajan Prasaila Yadav",
            "channel_id": "UC7MGytYslyvonNtKulTgvOA",
            "subscribers": 0,
            "avatar": None,
            "error": None
        },
        "facebook": {
            "connected": False,
            "page_name": "Movie Real",
            "page_id": FB_PAGE_ID or "1454914534367898",
            "picture": None,
            "error": None
        }
    }

    # 1. YouTube Status
    if YOUTUBE_AVAILABLE and YOUTUBE_TOKEN_FILE.exists():
        try:
            with open(YOUTUBE_TOKEN_FILE, "r", encoding="utf-8") as f:
                token_data = json.load(f)
            creds = Credentials.from_authorized_user_info(token_data)
            service = build("youtube", "v3", credentials=creds)
            ch_res = service.channels().list(part="snippet,statistics", mine=True).execute()
            if ch_res.get("items"):
                ch = ch_res["items"][0]
                status["youtube"]["connected"] = True
                status["youtube"]["channel_title"] = ch["snippet"]["title"]
                status["youtube"]["channel_id"] = ch["id"]
                status["youtube"]["subscribers"] = int(ch["statistics"].get("subscriberCount", 0))
                status["youtube"]["avatar"] = ch["snippet"]["thumbnails"]["default"]["url"]
            else:
                status["youtube"]["error"] = "No channel found for authenticated user"
        except Exception as e:
            status["youtube"]["error"] = str(e)
    else:
        status["youtube"]["error"] = "youtube_token.json not found"

    # 2. Facebook Status
    if FB_ACCESS_TOKEN and FB_PAGE_ID:
        try:
            fb_url = f"https://graph.facebook.com/v21.0/{FB_PAGE_ID}"
            r = requests.get(fb_url, params={
                "fields": "id,name,picture{url}",
                "access_token": FB_ACCESS_TOKEN
            }, timeout=8)
            fb_data = r.json()
            if "error" in fb_data:
                err_msg = fb_data["error"].get("message", "Unknown FB error")
                status["facebook"]["error"] = err_msg
            else:
                status["facebook"]["connected"] = True
                status["facebook"]["page_name"] = fb_data.get("name")
                status["facebook"]["page_id"] = fb_data.get("id")
                if "picture" in fb_data and "data" in fb_data["picture"]:
                    status["facebook"]["picture"] = fb_data["picture"]["data"].get("url")
        except Exception as e:
            status["facebook"]["error"] = str(e)
    else:
        status["facebook"]["error"] = "FB_ACCESS_TOKEN or FB_PAGE_ID missing in .env"

    return status

# ==========================================================
# FFMPEG FRAME EXTRACTION
# ==========================================================
def extract_frame_from_video(video_path, timestamp_sec=1.0):
    if not os.path.exists(video_path):
        return None, f"Video file not found: {video_path}"

    thumb_name = f"thumb_{int(time.time())}_{uuid.uuid4().hex[:6]}.jpg"
    thumb_path = THUMB_DIR / thumb_name

    cmd = [
        "ffmpeg", "-y",
        "-ss", str(timestamp_sec),
        "-i", str(video_path),
        "-vframes", "1",
        "-q:v", "2",
        str(thumb_path)
    ]
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        if thumb_path.exists():
            return str(thumb_path), None
        return None, "FFmpeg succeeded but thumbnail was not created."
    except subprocess.CalledProcessError as e:
        return None, f"FFmpeg error: {e.stderr}"
    except Exception as e:
        return None, f"Extract frame failed: {str(e)}"

# ==========================================================
# YOUTUBE UPLOAD ENGINE
# ==========================================================
def publish_to_youtube(post, force_now=False):
    if not YOUTUBE_AVAILABLE:
        return False, "Google API client library not available"
    if not YOUTUBE_TOKEN_FILE.exists():
        return False, "youtube_token.json not found"

    video_path = post.get("video_path")
    if not video_path or not os.path.exists(video_path):
        return False, f"Video file does not exist: {video_path}"

    try:
        with open(YOUTUBE_TOKEN_FILE, "r", encoding="utf-8") as f:
            token_data = json.load(f)
        creds = Credentials.from_authorized_user_info(token_data)
        service = build("youtube", "v3", credentials=creds)

        body = {
            "snippet": {
                "title": post["title"][:100],
                "description": post.get("description", ""),
                "tags": post.get("tags") or [],
                "categoryId": "22"
            },
            "status": {
                "privacyStatus": post.get("privacy", "public"),
                "selfDeclaredMadeForKids": False
            }
        }

        # If post has a scheduled future time (and not forced to publish now), set publishAt
        if not force_now and post.get("publish_mode") == "scheduled" and post.get("scheduled_epoch"):
            sched_epoch = post["scheduled_epoch"]
            if sched_epoch > time.time() + 300:
                dt = datetime.datetime.fromtimestamp(sched_epoch, tz=datetime.timezone.utc)
                body["status"]["privacyStatus"] = "private"
                body["status"]["publishAt"] = dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")

        media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True)
        req = service.videos().insert(part="snippet,status", body=body, media_body=media)

        resp = None
        while resp is None:
            status, resp = req.next_chunk()

        video_id = resp.get("id")
        yt_url = f"https://youtu.be/{video_id}"

        # Upload custom thumbnail if exists
        thumb_path = post.get("thumbnail_path")
        if thumb_path and os.path.exists(thumb_path) and video_id:
            try:
                service.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(thumb_path))).execute()
            except Exception as te:
                print(f"[!] Warning: failed to upload thumbnail to YT: {te}")

        return True, {"id": video_id, "url": yt_url}
    except Exception as e:
        return False, str(e)

# ==========================================================
# FACEBOOK REELS UPLOAD ENGINE
# ==========================================================
def publish_to_facebook(post, force_now=False):
    if not FB_ACCESS_TOKEN or not FB_PAGE_ID:
        return False, "FB_ACCESS_TOKEN or FB_PAGE_ID missing in .env"

    video_path = post.get("video_path")
    if not video_path or not os.path.exists(video_path):
        return False, f"Video file does not exist: {video_path}"

    try:
        file_size = os.path.getsize(video_path)

        # Step 1: Initialize Resumable Upload
        init_url = f"https://graph.facebook.com/v21.0/{FB_PAGE_ID}/video_reels"
        init_res = requests.post(init_url, data={
            "upload_phase": "start",
            "access_token": FB_ACCESS_TOKEN
        }, timeout=15)
        init_data = init_res.json()

        if "video_id" not in init_data:
            return False, f"Facebook Reel init failed: {init_data}"

        video_id = init_data["video_id"]
        upload_url = init_data["upload_url"]

        # Step 2: Upload Binary
        with open(video_path, "rb") as vf:
            video_bytes = vf.read()

        up_headers = {
            "Authorization": f"OAuth {FB_ACCESS_TOKEN}",
            "offset": "0",
            "file_size": str(file_size)
        }
        up_res = requests.post(upload_url, headers=up_headers, data=video_bytes, timeout=60)
        up_data = up_res.json()
        if not up_data.get("success", False):
            return False, f"Facebook Reel binary transfer failed: {up_data}"

        # Step 3: Publish / Schedule
        finish_data = {
            "upload_phase": "finish",
            "access_token": FB_ACCESS_TOKEN,
            "video_id": video_id,
            "video_state": "PUBLISHED",
            "description": f"{post['title']}\n\n{post.get('description', '')}"
        }

        if not force_now and post.get("publish_mode") == "scheduled" and post.get("scheduled_epoch"):
            sched_epoch = int(post["scheduled_epoch"])
            now_ts = time.time()
            # Facebook Reels API only allows scheduling between 20 mins and 29 days in the future
            if (now_ts + 1200) <= sched_epoch <= (now_ts + 28 * 86400):
                finish_data["video_state"] = "SCHEDULED"
                finish_data["scheduled_publish_time"] = str(sched_epoch)

        fin_res = requests.post(init_url, data=finish_data, timeout=15)
        fin_data = fin_res.json()

        if fin_data.get("success", False):
            return True, {
                "id": video_id,
                "url": f"https://www.facebook.com/reel/{video_id}"
            }
        else:
            return False, f"Facebook Reel finish phase failed: {fin_data}"
    except Exception as e:
        return False, str(e)

# ==========================================================
# MASTER POST PUBLISHER
# ==========================================================
def publish_post_now(post_id, force_now=True):
    post = database.get_post_by_id(post_id)
    if not post:
        return False, "Post not found"

    database.update_post(post_id, {"status": "publishing"})

    platforms = post.get("platforms") or ["youtube"]
    results = post.get("results") or {}
    errors = []

    # 1. YouTube (skip if already published!)
    if "youtube" in platforms:
        yt_res = results.get("youtube", {})
        if yt_res.get("status") == "published":
            print(f"[*] Skipping YouTube for '{post['title']}' (already published).")
        elif force_now and yt_res.get("cloud_scheduled") and yt_res.get("id"):
            # Already uploaded to YouTube as scheduled/private -> flip to public immediately without re-upload
            try:
                with open(YOUTUBE_TOKEN_FILE, "r", encoding="utf-8") as f:
                    creds = Credentials.from_authorized_user_info(json.load(f))
                service = build("youtube", "v3", credentials=creds)
                service.videos().update(part="status", body={"id": yt_res["id"], "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}).execute()
                results["youtube"]["status"] = "published"
                results["youtube"]["error"] = None
            except Exception as e:
                results["youtube"]["status"] = "failed"
                results["youtube"]["error"] = str(e)
                errors.append(f"YouTube: {e}")
        else:
            ok, res = publish_to_youtube(post, force_now=force_now)
            if ok:
                results["youtube"] = {"status": "published", "id": res["id"], "url": res["url"], "error": None}
                database.add_notification("success", "YouTube Published", f'"{post["title"]}" is live on YouTube!', res["url"])
            else:
                results["youtube"] = {"status": "failed", "id": None, "url": None, "error": str(res)}
                errors.append(f"YouTube: {res}")
                database.add_notification("error", "YouTube Publish Failed", f'Error publishing "{post["title"]}": {res}')

    # 2. Facebook (skip if already published!)
    if "facebook" in platforms:
        fb_res = results.get("facebook", {})
        if fb_res.get("status") == "published":
            print(f"[*] Skipping Facebook for '{post['title']}' (already published).")
        elif force_now and fb_res.get("cloud_scheduled") and fb_res.get("id"):
            # Already uploaded to Facebook as scheduled -> publish immediately without re-upload
            try:
                fin_res = requests.post(f"https://graph.facebook.com/v21.0/{fb_res['id']}", data={"video_state": "PUBLISHED", "access_token": FB_ACCESS_TOKEN}, timeout=15).json()
                if fin_res.get("success", False):
                    results["facebook"]["status"] = "published"
                    results["facebook"]["error"] = None
                else:
                    raise Exception(str(fin_res))
            except Exception as e:
                results["facebook"]["status"] = "failed"
                results["facebook"]["error"] = str(e)
                errors.append(f"Facebook: {e}")
        else:
            ok, res = publish_to_facebook(post, force_now=force_now)
            if ok:
                results["facebook"] = {"status": "published", "id": res["id"], "url": res["url"], "error": None}
                database.add_notification("success", "Facebook Published", f'"{post["title"]}" is live on Facebook!', res["url"])
            else:
                results["facebook"] = {"status": "failed", "id": None, "url": None, "error": str(res)}
                errors.append(f"Facebook: {res}")
                database.add_notification("error", "Facebook Publish Failed", f'Error publishing "{post["title"]}": {res}')

    # 3. Instagram
    if "instagram" in platforms:
        results["instagram"] = {"status": "failed", "id": None, "url": None, "error": "Instagram Reels requires Facebook Graph Pages business linking"}

    final_status = "published" if not errors else ("published" if len(errors) < len(platforms) else "failed")
    database.update_post(post_id, {
        "status": final_status,
        "results": results,
        "published_at": int(time.time()) if final_status == "published" else None,
        "last_error": "; ".join(errors) if errors else ""
    })

    return (final_status == "published"), ("; ".join(errors) if errors else "Published successfully")

def cloud_schedule_post(post_id):
    """Pre-uploads a scheduled post directly to YouTube & Facebook servers so PC can be turned off."""
    post = database.get_post_by_id(post_id)
    if not post or post.get("status") != "scheduled":
        return

    platforms = post.get("platforms") or ["youtube"]
    results = post.get("results") or {}
    errors = []
    sched_epoch = int(post.get("scheduled_epoch") or 0)
    now_ts = time.time()

    if "youtube" in platforms and results.get("youtube", {}).get("status") not in ("published", "scheduled"):
        ok, res = publish_to_youtube(post, force_now=False)
        if ok:
            results["youtube"] = {"status": "scheduled", "cloud_scheduled": True, "id": res["id"], "url": res["url"], "error": None}
        else:
            results["youtube"] = {"status": "failed", "cloud_scheduled": False, "id": None, "url": None, "error": str(res)}
            errors.append(f"YouTube: {res}")

    if "facebook" in platforms and results.get("facebook", {}).get("status") not in ("published", "scheduled"):
        if sched_epoch > (now_ts + 28 * 86400):
            err_msg = "Schedule > 28 days (Facebook max cloud schedule is 28 days)"
            results["facebook"] = {"status": "failed", "cloud_scheduled": False, "id": None, "url": None, "error": err_msg}
            errors.append(f"Facebook: {err_msg}")
        else:
            ok, res = publish_to_facebook(post, force_now=False)
            if ok:
                results["facebook"] = {"status": "scheduled", "cloud_scheduled": True, "id": res["id"], "url": res["url"], "error": None}
            else:
                results["facebook"] = {"status": "failed", "cloud_scheduled": False, "id": None, "url": None, "error": str(res)}
                errors.append(f"Facebook: {res}")

    any_ok = any(results.get(p, {}).get("status") in ("scheduled", "published") for p in platforms)
    database.update_post(post_id, {
        "status": "scheduled" if any_ok else "failed",
        "results": results,
        "last_error": "; ".join(errors) if errors else ""
    })
    if any_ok:
        database.add_notification("success", "Cloud Scheduled", f'"{post["title"]}" uploaded to cloud servers — PC can be turned off!')

def sync_cloud_schedule_update(post_id):
    """Updates title/description/tags/schedule time on YouTube & Facebook servers when a scheduled post is edited."""
    post = database.get_post_by_id(post_id)
    if not post:
        return
    results = post.get("results") or {}
    yt_id = results.get("youtube", {}).get("id")
    if yt_id and YOUTUBE_AVAILABLE and YOUTUBE_TOKEN_FILE.exists():
        try:
            with open(YOUTUBE_TOKEN_FILE, "r", encoding="utf-8") as f:
                creds = Credentials.from_authorized_user_info(json.load(f))
            service = build("youtube", "v3", credentials=creds)
            body = {
                "id": yt_id,
                "snippet": {
                    "title": (post["title"] or "Video")[:100],
                    "description": post.get("description", ""),
                    "tags": post.get("tags") or [],
                    "categoryId": "22"
                },
                "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False}
            }
            if post.get("scheduled_epoch") and post["scheduled_epoch"] > time.time() + 300:
                dt = datetime.datetime.fromtimestamp(post["scheduled_epoch"], tz=datetime.timezone.utc)
                body["status"]["publishAt"] = dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")
            service.videos().update(part="snippet,status", body=body).execute()
        except Exception as e:
            print(f"[!] YouTube cloud update error: {e}")

    fb_id = results.get("facebook", {}).get("id")
    if fb_id and FB_ACCESS_TOKEN:
        try:
            upd = {"description": f"{post['title']}\n\n{post.get('description', '')}", "access_token": FB_ACCESS_TOKEN}
            sched_epoch = int(post.get("scheduled_epoch") or 0)
            if (time.time() + 1200) <= sched_epoch <= (time.time() + 28 * 86400):
                upd["scheduled_publish_time"] = str(sched_epoch)
            requests.post(f"https://graph.facebook.com/v21.0/{fb_id}", data=upd, timeout=15)
        except Exception as e:
            print(f"[!] Facebook cloud update error: {e}")

# ==========================================================
# BACKGROUND AUTO-SCHEDULER THREAD
# ==========================================================
_scheduler_running = False

def scheduler_worker():
    print("[*] MediaStudio Background Scheduler started.")
    while _scheduler_running:
        try:
            now = int(time.time())
            posts = database.get_all_posts(status_filter="scheduled")
            for post in posts:
                sched_epoch = post.get("scheduled_epoch")
                if sched_epoch and sched_epoch <= now:
                    res = post.get("results") or {}
                    plats = post.get("platforms") or []
                    all_cloud = all(res.get(p, {}).get("cloud_scheduled") and res.get(p, {}).get("status") == "scheduled" for p in plats)
                    if all_cloud:
                        for p in plats:
                            res[p]["status"] = "published"
                        database.update_post(post["id"], {"status": "published", "results": res, "published_at": now})
                    else:
                        print(f"[⏰] Post '{post['title']}' (ID: {post['id']}) is due! Publishing...")
                        database.add_notification("info", "Scheduled Post Triggered", f'Publishing "{post["title"]}"...')
                        publish_post_now(post["id"], force_now=False)
        except Exception as e:
            print(f"[!] Scheduler error: {e}")
        time.sleep(20)

def start_scheduler():
    global _scheduler_running
    if not _scheduler_running:
        _scheduler_running = True
        t = threading.Thread(target=scheduler_worker, daemon=True)
        t.start()
