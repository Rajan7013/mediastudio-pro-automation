import os
import sys
import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

PAGE_ID = os.getenv("FACEBOOK_PAGE_ID_2", "105483985558504")
TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN_2")
tz = datetime.timezone(datetime.timedelta(hours=5, minutes=45))

# 10 videos scheduled across 5 days: Monday 23 Nov to Friday 27 Nov
# Two slots per day: 6:00 AM and 12:00 PM
video_schedule = [
    # --- MONDAY, 23 NOV 2026 ---
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-fdown.net.mp4",
        "dt": datetime.datetime(2026, 11, 23, 6, 0, 0, tzinfo=tz),
        "title": "Superhit Movie Scene & Untold Real Facts Ep 1 🎬✨",
        "caption": (
            "सुपरहिट मूवी सीन और पर्दे के पीछे के अनसुने तथ्य! 🎬✨\n\n"
            "Follow @Superhit movie Scene and Real fact for legendary cinema moments & real facts!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodClassics #ViralReels #CinemaFacts #MovieScenes"
        )
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-fdown.net_2.mp4",
        "dt": datetime.datetime(2026, 11, 23, 12, 0, 0, tzinfo=tz),
        "title": "Classic Cinema Scene & Behind The Scenes Secrets Ep 2 🎭🔥",
        "caption": (
            "सिनेमा का वो यादगार दृश्य और अनसुने रोचक तथ्य! 🎭🔥\n\n"
            "Follow @Superhit movie Scene and Real fact for iconic Bollywood dialogues & facts!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodClassics #ViralVideo #CinemaSecrets"
        )
    },
    # --- TUESDAY, 24 NOV 2026 ---
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-fdown.net_3.mp4",
        "dt": datetime.datetime(2026, 11, 24, 6, 0, 0, tzinfo=tz),
        "title": "Legendary Movie Scene & Cinema History Ep 3 🎬✨",
        "caption": (
            "बॉलीवुड इतिहास का ऐसा दृश्य जिसने सबको चौंका दिया! 🎬🔥\n\n"
            "Follow @Superhit movie Scene and Real fact for daily movie facts & scenes!\n"
            "#SuperhitMovieScene #RealFacts #CinemaHistory #BollywoodClassics #ViralReels"
        )
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-fdown.net_4.mp4",
        "dt": datetime.datetime(2026, 11, 24, 12, 0, 0, tzinfo=tz),
        "title": "Unseen Movie Facts & Powerful Dialogue Ep 4 🎭✨",
        "caption": (
            "डायलॉग ऐसा जो दिल को छू जाए! अनसुने तथ्य 🎭✨\n\n"
            "Follow @Superhit movie Scene and Real fact for timeless movie moments!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodDialogues #MovieFacts #ViralVideo"
        )
    },
    # --- WEDNESDAY, 25 NOV 2026 ---
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net.mp4",
        "dt": datetime.datetime(2026, 11, 25, 6, 0, 0, tzinfo=tz),
        "title": "Superhit Movie Scene & Backstage Real Facts Ep 5 🎬🔥",
        "caption": (
            "फिल्म के इस सीन के पीछे की असली कहानी जानकर हैरान रह जाएंगे! 🎬✨\n\n"
            "Follow @Superhit movie Scene and Real fact for daily viral movie reels!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodReels #CinemaMoments #ViralReels"
        )
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net_2.mp4",
        "dt": datetime.datetime(2026, 11, 25, 12, 0, 0, tzinfo=tz),
        "title": "Iconic Cinema Masterstroke & Real Facts Ep 6 🎭🔥",
        "caption": (
            "सिनेमा का वो ऐतिहासिक दृश्य जो कभी पुराना नहीं होता! 🎭🔥\n\n"
            "Follow @Superhit movie Scene and Real fact for classic Bollywood moments!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodClassics #IconicScenes #CinemaFacts"
        )
    },
    # --- THURSDAY, 26 NOV 2026 ---
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net_3.mp4",
        "dt": datetime.datetime(2026, 11, 26, 6, 0, 0, tzinfo=tz),
        "title": "Golden Era Movie Scene & Film Making Facts Ep 7 🎬✨",
        "caption": (
            "फिल्म मेकिंग का अद्भुत नमूना और यादगार डायलॉग! 🎬✨\n\n"
            "Follow @Superhit movie Scene and Real fact for the best cinema clips!\n"
            "#SuperhitMovieScene #RealFacts #GoldenEra #BollywoodClassics #ViralReels"
        )
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net_4.mp4",
        "dt": datetime.datetime(2026, 11, 26, 12, 0, 0, tzinfo=tz),
        "title": "Powerful Dramatic Scene & Actor Real Facts Ep 8 🎭🔥",
        "caption": (
            "रौंगटे खड़े कर देने वाला दृश्य और कलाकारों के अनसुने किस्से! 🎭🔥\n\n"
            "Follow @Superhit movie Scene and Real fact for legendary film scenes!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodActors #CinemaScenes #ViralVideo"
        )
    },
    # --- FRIDAY, 27 NOV 2026 ---
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net_5.mp4",
        "dt": datetime.datetime(2026, 11, 27, 6, 0, 0, tzinfo=tz),
        "title": "Superhit Movie Scene & Unknown Shooting Facts Ep 9 🎬✨",
        "caption": (
            "शूटिंग के दौरान क्या हुआ था? जानिए इस ऐतिहासिक सीन की कहानी! 🎬✨\n\n"
            "Follow @Superhit movie Scene and Real fact for backstage cinema insights!\n"
            "#SuperhitMovieScene #RealFacts #ShootingSecrets #BollywoodReels #ViralReels"
        )
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Superhit-movie-Scene-and-Real-fact-on-Reels-fdown.net_6.mp4",
        "dt": datetime.datetime(2026, 11, 27, 12, 0, 0, tzinfo=tz),
        "title": "Ultimate Cinema Climax & Real Facts Ep 10 🎭🔥",
        "caption": (
            "बॉलीवुड का सबसे धमाकेदार सीन और अनसुने तथ्य! 🎭🔥\n\n"
            "Follow @Superhit movie Scene and Real fact for the ultimate cinema moments!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodClassics #MovieClimax #CinemaFacts"
        )
    }
]

print("="*60)
print(f"🚀 BATCH SCHEDULING 10 VIDEOS TO PAGE: Superhit movie Scene and Real fact")
print(f"Page ID: {PAGE_ID}")
print("Schedule: 2 Videos/Day at 6:00 AM & 12:00 PM (Monday 23 Nov - Friday 27 Nov)")
print("="*60)

url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/videos"
scheduled_success = []

for idx, item in enumerate(video_schedule, 1):
    fpath = item["file"]
    fname = os.path.basename(fpath)
    target_dt = item["dt"]
    ts = int(target_dt.timestamp())
    t_str = target_dt.strftime('%a, %d-%b at %I:%M %p')

    if not os.path.exists(fpath):
        print(f"\n[{idx}/10] File not found: {fpath}")
        continue

    fsize = os.path.getsize(fpath) / (1024 * 1024)
    print(f"\n[{idx}/10] Uploading: {fname} ({fsize:.2f} MB)")
    print(f"       Slot: {t_str} (UNIX: {ts})")

    with open(fpath, "rb") as f:
        files = {
            "source": (fname, f, "video/mp4")
        }
        data = {
            "access_token": TOKEN,
            "title": item["title"],
            "description": item["caption"],
            "published": "false",
            "scheduled_publish_time": str(ts)
        }
        res = requests.post(url, files=files, data=data)

    print("       Status:", res.status_code)
    try:
        resp = res.json()
        print("       Response:", resp)
        if "id" in resp:
            vid = resp["id"]
            scheduled_success.append((fname, vid, t_str))
            print(f"       🎉 SUCCESS! Video ID: {vid}")
        else:
            print(f"       [Warning] Error: {resp}")
    except Exception as e:
        print("       Error reading response:", res.text)

print("\n" + "="*60)
print(f"SCHEDULING COMPLETE! {len(scheduled_success)} / {len(video_schedule)} videos scheduled on Page 2!")
for fn, vid, tm in scheduled_success:
    print(f" • {tm} -> {fn} (ID: {vid})")
print("="*60)
