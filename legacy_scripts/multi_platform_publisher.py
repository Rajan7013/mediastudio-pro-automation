import os
import sys
import time
import argparse
import requests
from dotenv import load_dotenv

# Load all environment variables from .env
load_dotenv()

# ==============================================================
# CONFIGURATION FROM .ENV
# ==============================================================
FB_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID", "").strip()
FB_PAGE_ACCESS_TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN", "").strip()
IG_ACCOUNT_ID = os.getenv("INSTAGRAM_ACCOUNT_ID", "").strip()
GRAPH_API_VERSION = "v21.0"
BASE_GRAPH_URL = f"https://graph.facebook.com/{GRAPH_API_VERSION}"

# ==============================================================
# FACEBOOK REEL UPLOAD (3-STAGE GRAPH API RESUMABLE UPLOAD)
# ==============================================================
def upload_facebook_reel(video_path: str, description: str):
    """Uploads a vertical 9:16 video as a Facebook Page Reel using Meta Graph API."""
    if not FB_PAGE_ID or not FB_PAGE_ACCESS_TOKEN:
        print("\n[Facebook] Skipped: FACEBOOK_PAGE_ID or FACEBOOK_PAGE_ACCESS_TOKEN is missing in .env")
        return None

    if not os.path.exists(video_path):
        print(f"[Facebook] Error: File '{video_path}' does not exist!")
        return None

    file_size = os.path.getsize(video_path)
    print(f"\n==================================================")
    print(f" [Facebook Reel] Initializing Upload: {video_path}")
    print(f" Page ID: {FB_PAGE_ID} | Size: {file_size / (1024*1024):.2f} MB")
    print(f"==================================================")

    # Stage 1: Initialize Upload Session
    init_url = f"{BASE_GRAPH_URL}/{FB_PAGE_ID}/video_reels"
    init_payload = {
        "upload_phase": "start",
        "access_token": FB_PAGE_ACCESS_TOKEN
    }
    init_res = requests.post(init_url, data=init_payload).json()

    if "video_id" not in init_res or "upload_url" not in init_res:
        print(f"[Facebook] Init Failed: {init_res}")
        return None

    video_id = init_res["video_id"]
    upload_url = init_res["upload_url"]
    print(f"[Facebook] Session initialized. Video ID: {video_id}")

    # Stage 2: Transfer Video Binary
    with open(video_path, "rb") as f:
        headers = {
            "Authorization": f"OAuth {FB_PAGE_ACCESS_TOKEN}",
            "offset": "0",
            "file_size": str(file_size)
        }
        upload_res = requests.post(upload_url, headers=headers, data=f).json()

    if not upload_res.get("success", False):
        print(f"[Facebook] Binary Upload Failed: {upload_res}")
        return None

    print("[Facebook] Video bytes uploaded successfully.")

    # Stage 3: Publish Reel
    publish_url = f"{BASE_GRAPH_URL}/{FB_PAGE_ID}/video_reels"
    publish_payload = {
        "upload_phase": "finish",
        "access_token": FB_PAGE_ACCESS_TOKEN,
        "video_id": video_id,
        "video_state": "PUBLISHED",
        "description": description
    }
    publish_res = requests.post(publish_url, data=publish_payload).json()

    if publish_res.get("success", False):
        print(f">>> [Facebook] REEL PUBLISHED SUCCESSFULLY! Video ID: {video_id} <<<")
        return video_id
    else:
        print(f"[Facebook] Publish Failed: {publish_res}")
        return None

# ==============================================================
# INSTAGRAM REEL UPLOAD (CONTAINER FLOW)
# ==============================================================
def upload_instagram_reel(video_public_url: str, caption: str):
    """
    Publishes an Instagram Reel via Meta Graph API Container Workflow.
    Note: Meta requires video_url to be a publicly accessible HTTPS link (e.g., S3, Google Cloud, or public host).
    """
    if not IG_ACCOUNT_ID or not FB_PAGE_ACCESS_TOKEN:
        print("\n[Instagram] Skipped: INSTAGRAM_ACCOUNT_ID or FACEBOOK_PAGE_ACCESS_TOKEN is missing in .env")
        return None

    print(f"\n==================================================")
    print(f" [Instagram Reel] Initializing Container Flow")
    print(f" IG Account ID: {IG_ACCOUNT_ID}")
    print(f"==================================================")

    # Step 1: Create Media Container
    container_url = f"{BASE_GRAPH_URL}/{IG_ACCOUNT_ID}/media"
    container_payload = {
        "media_type": "REELS",
        "video_url": video_public_url,
        "caption": caption,
        "access_token": FB_PAGE_ACCESS_TOKEN
    }
    container_res = requests.post(container_url, data=container_payload).json()

    if "id" not in container_res:
        print(f"[Instagram] Container creation failed: {container_res}")
        return None

    container_id = container_res["id"]
    print(f"[Instagram] Container created (ID: {container_id}). Waiting for video processing...")

    # Step 2: Poll Container Status until READY
    status_url = f"{BASE_GRAPH_URL}/{container_id}"
    params = {"fields": "status_code", "access_token": FB_PAGE_ACCESS_TOKEN}

    for _ in range(30):
        time.sleep(5)
        st_res = requests.get(status_url, params=params).json()
        code = st_res.get("status_code", "")
        print(f"  Container status: {code}")
        if code == "FINISHED":
            break
        elif code in ("ERROR", "EXPIRED"):
            print(f"[Instagram] Processing error: {st_res}")
            return None

    # Step 3: Publish Container
    pub_url = f"{BASE_GRAPH_URL}/{IG_ACCOUNT_ID}/media_publish"
    pub_payload = {
        "creation_id": container_id,
        "access_token": FB_PAGE_ACCESS_TOKEN
    }
    pub_res = requests.post(pub_url, data=pub_payload).json()

    if "id" in pub_res:
        ig_post_id = pub_res["id"]
        print(f">>> [Instagram] REEL PUBLISHED SUCCESSFULLY! Post ID: {ig_post_id} <<<")
        return ig_post_id
    else:
        print(f"[Instagram] Publish error: {pub_res}")
        return None

# ==============================================================
# MAIN MULTI-PLATFORM CLI ROUTER
# ==============================================================
def main():
    parser = argparse.ArgumentParser(description="Multi-Platform Auto-Publisher for YouTube Shorts, Facebook Reels & Instagram")
    parser.add_argument("--video", required=True, help="Local path to MP4 video")
    parser.add_argument("--title", required=True, help="Title / Primary Hook")
    parser.add_argument("--caption", default="", help="Full caption with #hashtags for FB & Instagram")
    parser.add_argument("--playlist", default=None, help="Target Playlist name")
    parser.add_argument("--schedule", default=None, help="Schedule ISO timestamp (e.g. 2026-11-25T18:00:00)")
    parser.add_argument("--platforms", default="all", choices=["all", "youtube", "facebook", "instagram"], help="Target platforms")
    parser.add_argument("--video_url", default=None, help="Public URL of video (Required only for Instagram API)")

    args = parser.parse_args()
    desc = args.caption if args.caption else args.title

    # 1. YouTube Upload
    if args.platforms in ("all", "youtube"):
        try:
            import youtube_uploader
            yt_args = argparse.Namespace(
                video=args.video,
                title=args.title,
                description=desc,
                tags="Shorts,viral,trending",
                category_id=os.getenv("DEFAULT_YOUTUBE_CATEGORY_ID", "27"),
                privacy=os.getenv("DEFAULT_YOUTUBE_PRIVACY", "public"),
                schedule=args.schedule,
                playlist=args.playlist
            )
            youtube_uploader.upload_video(yt_args)
        except Exception as e:
            print(f"[YouTube] Upload error: {e}")

    # 2. Facebook Page Reel Upload
    if args.platforms in ("all", "facebook"):
        upload_facebook_reel(args.video, desc)

    # 3. Instagram Reel Upload
    if args.platforms in ("all", "instagram"):
        if args.video_url:
            upload_instagram_reel(args.video_url, desc)
        else:
            print("\n[Instagram] Note: To auto-publish via Instagram API, provide a public HTTPS link via --video_url")
            print("Alternatively, copy the generated caption and upload directly to Instagram mobile.")

if __name__ == "__main__":
    main()
