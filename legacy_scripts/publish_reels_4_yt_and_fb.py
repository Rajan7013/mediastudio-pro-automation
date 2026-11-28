import os
import sys
import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

# Google / YouTube imports
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials

# Meta / Facebook
from multi_platform_publisher import upload_facebook_reel

VIDEO_PATH = r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net_4.mp4"
FILENAME = os.path.basename(VIDEO_PATH)

if not os.path.exists(VIDEO_PATH):
    print(f"[Error] File not found: {VIDEO_PATH}")
    sys.exit(1)

TITLE = "Superhit Movie Scene & Unknown Real Facts Part 4 🎬✨ | #shorts #viral"
DESCRIPTION = """सुपरहिट मूवी सीन और पर्दे के पीछे के अनसुने तथ्य! 🎬✨

Follow Movie Real for legendary cinema scenes, dialogues, and cinema facts!

#SuperhitMovieScene #RealFacts #BollywoodClassics #MovieReal #ViralVideo #CinemaFacts #Shorts #YouTubeShorts
"""
TAGS = ["SuperhitMovieScene", "RealFacts", "BollywoodClassics", "MovieReal", "Shorts", "YouTubeShorts", "Viral"]

print("="*60)
print(f"🚀 PROCESSING: {FILENAME}")
print("="*60)

# ==========================================================
# PART 1: YOUTUBE SHORTS (SCHEDULE FOR TODAY 12:00 PM LOCAL)
# ==========================================================
# Today 12:00 PM Local (+05:45) is 06:15 AM UTC
yt_publish_at = "2026-11-23T06:15:00.000Z"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]

TOKEN_FILE = "youtube_token.json"

if os.path.exists(TOKEN_FILE):
    print(f"\n[1/2] Scheduling on YouTube Shorts for Today at 12:00 PM ({yt_publish_at})...")
    try:
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        youtube = build("youtube", "v3", credentials=creds)

        media = MediaFileUpload(VIDEO_PATH, chunksize=-1, resumable=True, mimetype="video/mp4")
        body = {
            "snippet": {
                "title": TITLE,
                "description": DESCRIPTION,
                "tags": TAGS,
                "categoryId": "24"  # Entertainment
            },
            "status": {
                "privacyStatus": "private",
                "publishAt": yt_publish_at,
                "selfDeclaredMadeForKids": False
            }
        }

        insert_req = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media
        )

        res = None
        while res is None:
            status, res = insert_req.next_chunk()
            if status:
                print(f"  Uploading to YouTube... {int(status.progress() * 100)}%")

        yt_id = res.get("id")
        print(f"🎉 [YouTube SUCCESS] Video Scheduled! ID: {yt_id}")
        print(f"Watch URL: https://youtube.com/shorts/{yt_id}")
    except Exception as e:
        print(f"[YouTube Error] {e}")
else:
    print(f"[YouTube Warning] {TOKEN_FILE} not found, skipping YouTube.")

# ==========================================================
# PART 2: FACEBOOK PAGE REEL (PUBLISH TO MOVIE REAL)
# ==========================================================
print(f"\n[2/2] Publishing to Facebook Page 'Movie Real'...")
fb_res = upload_facebook_reel(VIDEO_PATH, DESCRIPTION)
if fb_res:
    print(f"🎉 [Facebook SUCCESS] Live Reel Video ID: {fb_res}")
    print(f"Live URL: https://www.facebook.com/reel/{fb_res}")
else:
    print("[Facebook Error] Upload failed.")

print("\n" + "="*60)
print("COMPLETED BOTH PLATFORMS!")
print("="*60)
