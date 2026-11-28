import os
import sys
import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN")

tz = datetime.timezone(datetime.timedelta(hours=5, minutes=45))

# 3 videos to schedule according to 6:00 AM and 12:00 PM daily schedule
schedule_plan = [
    {
        "path": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-fdown.net_4.mp4",
        "dt": datetime.datetime(2026, 11, 26, 12, 0, 0, tzinfo=tz),
        "title": "Superhit Movie Scene & Real Facts Part 4 🎬✨",
        "caption": (
            "सुपरहिट मूवी सीन और पर्दे के पीछे के अनसुने तथ्य! 🎬✨\n\n"
            "Follow @Movie Real for legendary cinema scenes, dialogues, and cinema facts!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodClassics #MovieReal #ViralVideo #CinemaFacts"
        )
    },
    {
        "path": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net_5.mp4",
        "dt": datetime.datetime(2026, 11, 27, 6, 0, 0, tzinfo=tz),
        "title": "Iconic Bollywood Scenes & Classic Dialogues Part 5 🎭✨",
        "caption": (
            "बॉलीवुड का वो यादगार दृश्य और दमदार संवाद! 🎭🔥\n\n"
            "Follow @Movie Real for best dialogues, classic scenes, and legendary moments!\n"
            "#MovieReal #BollywoodScenes #ViralReels #CinemaMoments #BollywoodClassics"
        )
    },
    {
        "path": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net_6.mp4",
        "dt": datetime.datetime(2026, 11, 27, 12, 0, 0, tzinfo=tz),
        "title": "Superhit Movie Scene & Unknown Cinema Facts Part 6 🎬🔥",
        "caption": (
            "सुपरहिट मूवी सीन और पर्दे के पीछे के अनसुने रहस्य! 🎬✨\n\n"
            "Follow @Movie Real for legendary cinema scenes, dialogues, and cinema facts!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodClassics #MovieReal #ViralReels #CinemaFacts"
        )
    }
]

print("="*60)
print("🕒 BATCH SCHEDULING NEXT 3 VIDEOS ON FACEBOOK (Movie Real)")
print("="*60)

url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/videos"
scheduled_results = []

for idx, item in enumerate(schedule_plan, 1):
    file_path = item["path"]
    filename = os.path.basename(file_path)
    target_dt = item["dt"]
    scheduled_timestamp = int(target_dt.timestamp())

    if not os.path.exists(file_path):
        print(f"\n[Error] File not found: {file_path}")
        continue

    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    time_str = target_dt.strftime('%A, %d %B %Y at %I:%M %p')
    print(f"\n[{idx}/3] Uploading & Scheduling: {filename} ({file_size_mb:.2f} MB)")
    print(f"      Target Time: {time_str} (UNIX: {scheduled_timestamp})")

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

    print("      HTTP Status:", res.status_code)
    try:
        resp_json = res.json()
        print("      Response:", resp_json)
        if "id" in resp_json:
            vid = resp_json["id"]
            scheduled_results.append((filename, vid, time_str))
            print(f"      🎉 SUCCESS! Scheduled Video ID: {vid}")
        else:
            print(f"      [Warning] Could not schedule {filename}: {resp_json}")
    except Exception as e:
        print("      Error parsing response:", res.text)

print("\n" + "="*60)
print(f"BATCH SCHEDULING COMPLETE: {len(scheduled_results)} / {len(schedule_plan)} scheduled successfully!")
for fn, vid, tm in scheduled_results:
    print(f" • {fn} -> Video ID: {vid} (Goes live on {tm})")
print("="*60)
