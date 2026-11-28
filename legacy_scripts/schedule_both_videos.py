import os
import sys
import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN")

videos_to_schedule = [
    {
        "path": r"C:\Users\rajan\Downloads\Video\Facebook.mp4",
        "title": "Iconic Cinema Scene | Facebook Special 🎬🔥",
        "caption": (
            "बॉलीवुड का सदाबहार और धमाकेदार दृश्य! 🎬✨\n\n"
            "Follow @Movie Real for the best cinema scenes, dialogues, and classic moments!\n"
            "#MovieReal #BollywoodScenes #ViralReels #CinemaMoments #BollywoodClassics"
        )
    },
    {
        "path": r"C:\Users\rajan\Downloads\Video\AQOyX_9Izh-WXDaS1fk3NeXpFaR2bt69jsJJ8qZzngyslSi5g_scVNu8hS1u0QzoR_zhoGLsg0dj1jzfRhB1r_fsSOqI5YYfiyXnLGucWOD4Zw.mp4",
        "title": "Masterstroke Cinema Dialogue & Scene 🎭🔥",
        "caption": (
            "रौंगटे खड़े कर देने वाला अभिनय और दमदार संवाद! 🎭🔥\n\n"
            "Follow @Movie Real for timeless performances and iconic movie moments!\n"
            "#MovieReal #BestScenes #EpicDialogues #BollywoodReels #ViralVideo"
        )
    }
]

# Tuesday, 24 November 2026 at 6:00 PM (18:00) Local Time (+05:45)
target_dt = datetime.datetime(2026, 11, 24, 18, 0, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=5, minutes=45)))
scheduled_timestamp = int(target_dt.timestamp())

print("="*60)
print("🕒 BATCH SCHEDULING 2 VIDEOS ON FACEBOOK (Movie Real)")
print(f"Target Time (Local): {target_dt}")
print(f"Target Time (UTC):   {target_dt.astimezone(datetime.timezone.utc)}")
print(f"UNIX Timestamp:      {scheduled_timestamp}")
print("="*60)

url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/videos"
scheduled_results = []

for idx, item in enumerate(videos_to_schedule, 1):
    file_path = item["path"]
    filename = os.path.basename(file_path)

    if not os.path.exists(file_path):
        print(f"\n[Error] File not found: {file_path}")
        continue

    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    print(f"\n[{idx}/2] Uploading & Scheduling: {filename} ({file_size_mb:.2f} MB)...")

    with open(file_path, "rb") as f:
        files = {
            "source": (filename, f, "video/mp4")
        }
        data = {
            "access_token": TOKEN,
            "title": item["title"],
            "description": item["caption"],
            "published": "false",
            "scheduled_publish_time": str(scheduled_timestamp)
        }
        res = requests.post(url, files=files, data=data)

    print("HTTP Status:", res.status_code)
    try:
        resp_json = res.json()
        print("Response:", resp_json)
        if "id" in resp_json:
            vid = resp_json["id"]
            scheduled_results.append((filename, vid))
            print(f"🎉 SUCCESS! Scheduled Video ID: {vid}")
        else:
            print(f"[Warning] Failed to schedule {filename}: {resp_json}")
    except Exception as e:
        print("Error parsing response:", res.text)

print("\n" + "="*60)
print(f"ALL SCHEDULING COMPLETED! Successfully scheduled: {len(scheduled_results)} / {len(videos_to_schedule)}")
for fn, vid in scheduled_results:
    print(f" • {fn} -> Video ID: {vid} (Goes live on {target_dt.strftime('%d-%b-%Y at %I:%M %p')})")
print("="*60)
