import os
import sys
import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN")
VIDEO_PATH = r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-fdown.net.mp4"

# 2026-11-24 12:00 PM in Nepal Time (+05:45)
# Target: 2026-11-24 12:00:00+05:45
target_dt = datetime.datetime(2026, 11, 24, 12, 0, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=5, minutes=45)))
scheduled_timestamp = int(target_dt.timestamp())

print("="*60)
print("🕒 SCHEDULING FACEBOOK POST")
print(f"Target Time (Local): {target_dt}")
print(f"Target Time (UTC):   {target_dt.astimezone(datetime.timezone.utc)}")
print(f"UNIX Timestamp:      {scheduled_timestamp}")
print(f"File: {VIDEO_PATH} ({os.path.getsize(VIDEO_PATH)/(1024*1024):.2f} MB)")
print("="*60)

title = "Superhit Movie Scene & Real Facts 🎬🔥"
caption = (
    "सुपरहिट मूवी सीन और अनसुने रोचक तथ्य! 🎬✨\n\n"
    "Follow @Movie Real for legendary cinema scenes, backstage facts, and iconic dialogues!\n"
    "#SuperhitMovieScene #RealFacts #BollywoodClassics #MovieReal #ViralVideo #CinemaFacts"
)

# Method 1: Scheduling via /{PAGE_ID}/videos endpoint (Standard Video with scheduled_publish_time)
url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/videos"

with open(VIDEO_PATH, "rb") as f:
    files = {
        "source": (os.path.basename(VIDEO_PATH), f, "video/mp4")
    }
    data = {
        "access_token": TOKEN,
        "title": title,
        "description": caption,
        "published": "false",
        "scheduled_publish_time": str(scheduled_timestamp)
    }
    print(f"\n--> Uploading and scheduling video to Page {PAGE_ID}...")
    res = requests.post(url, files=files, data=data)
    
print("HTTP Status Code:", res.status_code)
try:
    resp_json = res.json()
    print("Response JSON:", resp_json)
    if "id" in resp_json:
        vid = resp_json["id"]
        print("\n" + "="*60)
        print(f"🎉 SUCCESS! Video scheduled successfully on Facebook Page!")
        print(f"Video ID: {vid}")
        print(f"Scheduled Publish Time: {target_dt.strftime('%A, %d %B %Y at %I:%M %p')}")
        print("="*60)
    else:
        print("[Notice] Could not schedule:", resp_json)
except Exception as e:
    print("Raw text response:", res.text)
