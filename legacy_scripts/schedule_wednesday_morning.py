import os
import sys
import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN")

video_path = r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-fdown.net_3.mp4"

if not os.path.exists(video_path):
    print(f"[Error] File not found: {video_path}")
    sys.exit(1)

# Wednesday, 25 November 2026 at 6:00 AM (06:00:00) Local Time (+05:45)
target_dt = datetime.datetime(2026, 11, 25, 6, 0, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=5, minutes=45)))
scheduled_timestamp = int(target_dt.timestamp())

file_size_mb = os.path.getsize(video_path) / (1024 * 1024)
filename = os.path.basename(video_path)

print("="*60)
print("🕒 SCHEDULING WEDNESDAY MORNING VIDEO ON FACEBOOK (Movie Real)")
print(f"File: {filename} ({file_size_mb:.2f} MB)")
print(f"Target Time (Local): {target_dt} ({target_dt.strftime('%A, %d %B %Y at %I:%M %p')})")
print(f"Target Time (UTC):   {target_dt.astimezone(datetime.timezone.utc)}")
print(f"UNIX Timestamp:      {scheduled_timestamp}")
print("="*60)

title = "Superhit Movie Scene & Unknown Real Facts Part 3 🎬✨"
caption = (
    "सुपरहिट मूवी सीन और पर्दे के पीछे के अनसुने रहस्य! 🎬✨\n\n"
    "Follow @Movie Real for legendary cinema scenes, dialogues, and cinema facts!\n"
    "#SuperhitMovieScene #RealFacts #BollywoodClassics #MovieReal #ViralReels #CinemaFacts"
)

url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/videos"

with open(video_path, "rb") as f:
    files = {
        "source": (filename, f, "video/mp4")
    }
    data = {
        "access_token": TOKEN,
        "title": title,
        "description": caption,
        "published": "false",
        "scheduled_publish_time": str(scheduled_timestamp)
    }
    print(f"\n--> Uploading & Scheduling {filename}...")
    res = requests.post(url, files=files, data=data)

print("HTTP Status:", res.status_code)
try:
    resp_json = res.json()
    print("Response:", resp_json)
    if "id" in resp_json:
        vid = resp_json["id"]
        print("\n" + "="*60)
        print(f"🎉 SUCCESS! Video scheduled successfully on Facebook Page!")
        print(f"Video ID: {vid}")
        print(f"Scheduled Publish Time: {target_dt.strftime('%A, %d %B %Y at %I:%M %p')}")
        print("="*60)
    else:
        print("[Warning] Could not schedule:", resp_json)
except Exception as e:
    print("Raw response:", res.text)
