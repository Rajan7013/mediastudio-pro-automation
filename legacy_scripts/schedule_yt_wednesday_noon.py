import os
import sys
import datetime
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials

VIDEO_PATH = r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net_5.mp4"
FILENAME = os.path.basename(VIDEO_PATH)

if not os.path.exists(VIDEO_PATH):
    print(f"[Error] File not found: {VIDEO_PATH}")
    sys.exit(1)

# Wednesday, 25 November 2026 at 12:00 PM (Noon) Local Time (+05:45)
# In UTC: 2026-11-25T06:15:00.000Z
yt_publish_at = "2026-11-25T06:15:00.000Z"

TITLE = "Superhit Movie Scene & Unknown Real Facts Part 6 🎬✨ | #shorts #viral"
DESCRIPTION = """सुपरहिट मूवी सीन और पर्दे के पीछे के अनसुने तथ्य! 🎬✨

Follow Movie Real for timeless cinema scenes, dialogues, and classic moments!

#SuperhitMovieScene #RealFacts #BollywoodClassics #MovieReal #ViralVideo #CinemaFacts #Shorts #YouTubeShorts
"""
TAGS = ["SuperhitMovieScene", "RealFacts", "BollywoodClassics", "MovieReal", "Shorts", "YouTubeShorts", "Viral"]

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]

TOKEN_FILE = "youtube_token.json"

if not os.path.exists(TOKEN_FILE):
    print(f"[Error] {TOKEN_FILE} not found!")
    sys.exit(1)

print("="*60)
print(f"🚀 SCHEDULING YOUTUBE SHORTS: {FILENAME}")
print(f"Target Schedule: Wednesday, 25 Nov 2026 at 12:00 PM (Noon) (+05:45)")
print(f"UTC Timestamp:   {yt_publish_at}")
print("="*60)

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

print("\n--> Uploading to YouTube...")
res = None
while res is None:
    status, res = insert_req.next_chunk()
    if status:
        print(f"  Uploading... {int(status.progress() * 100)}%")

yt_id = res.get("id")
print("\n" + "="*60)
print(f"🎉 SUCCESS! Video scheduled on YouTube Shorts!")
print(f"Video ID: {yt_id}")
print(f"Watch URL: https://youtube.com/shorts/{yt_id}")
print(f"Scheduled Go-Live: Wednesday, 25 November 2026 at 12:00 PM (Noon)")
print("="*60)
