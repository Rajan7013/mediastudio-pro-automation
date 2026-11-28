import os
import sys
import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

PAGE_ID = os.getenv("FACEBOOK_PAGE_ID_2", "105483985558504")
TOKEN = os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN_2")
tz = datetime.timezone(datetime.timedelta(hours=5, minutes=45))

# Remaining 6 videos to complete full 17-video schedule on Page 2
# Slots: Saturday 28 Nov, Sunday 29 Nov, Monday 30 Nov (6:00 AM & 12:00 PM)
remaining_plan = [
    # --- SATURDAY, 28 NOV 2026 ---
    {
        "file": r"C:\Users\rajan\Downloads\Video\Nana_Patekar_Facebook_58s.mp4",
        "dt": datetime.datetime(2026, 11, 28, 6, 0, 0, tzinfo=tz),
        "title": "नाना पाटेकर का रौंगटे खड़े कर देने वाला डायलॉग! 🔥🎬",
        "caption": (
            "नाना पाटेकर का रौंगटे खड़े कर देने वाला अभिनय और दमदार संवाद! 🔥🎬\n\n"
            "Follow @Superhit movie Scene and Real fact for legendary Bollywood dialogues and scenes!\n"
            "#NanaPatekar #SuperhitMovieScene #RealFacts #BollywoodClassics #ViralReels"
        )
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Full_Clip_Facebook_Edit.mp4",
        "dt": datetime.datetime(2026, 11, 28, 12, 0, 0, tzinfo=tz),
        "title": "नाना पाटेकर का विस्फोटक रूप | वजूद विशेष 🎭🔥",
        "caption": (
            "फिल्म वजूद का वो ऐतिहासिक सीन जिसने सिनेमा में तहलका मचा दिया था! 🎭🔥\n\n"
            "Follow @Superhit movie Scene and Real fact for timeless cinema moments!\n"
            "#NanaPatekar #Wajood #SuperhitMovieScene #RealFacts #BollywoodDialogues #ViralVideo"
        )
    },
    # --- SUNDAY, 29 NOV 2026 ---
    {
        "file": r"C:\Users\rajan\Downloads\Video\Facebook.mp4",
        "dt": datetime.datetime(2026, 11, 29, 6, 0, 0, tzinfo=tz),
        "title": "बॉलीवुड का सदाबहार और धमाकेदार दृश्य 🎬✨",
        "caption": (
            "बॉलीवुड का ऐसा सीन जिसे देखकर हर कोई तालियां बजाने लगे! 🎬✨\n\n"
            "Follow @Superhit movie Scene and Real fact for the best movie scenes & backstage facts!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodScenes #ViralReels #CinemaMoments"
        )
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Facebook_2.mp4",
        "dt": datetime.datetime(2026, 11, 29, 12, 0, 0, tzinfo=tz),
        "title": "दमदार अभिनय और यादगार सिनेमा पल 🎭🔥",
        "caption": (
            "सिनेमा का वो दृश्य जो हमेशा याद रहता है! 🎭🔥\n\n"
            "Follow @Superhit movie Scene and Real fact for iconic Bollywood dialogues & facts!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodClassics #ViralVideo #CinemaSecrets"
        )
    },
    # --- MONDAY, 30 NOV 2026 ---
    {
        "file": r"C:\Users\rajan\Downloads\Video\Wajood_Facebook_Final-2.mp4",
        "dt": datetime.datetime(2026, 11, 30, 6, 0, 0, tzinfo=tz),
        "title": "वजूद (1998) का सबसे ऐतिहासिक और भावुक दृश्य | नाना पाटेकर 🔥",
        "caption": (
            "वजूद का वह सीन जिसे देखकर आंखें भर आएं! नाना पाटेकर का सर्वश्रेष्ठ अभिनय 🎭🔥\n\n"
            "Follow @Superhit movie Scene and Real fact for legendary classic cinema scenes!\n"
            "#NanaPatekar #Wajood #SuperhitMovieScene #RealFacts #BollywoodClassics #ViralVideo"
        )
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\AQOyX_9Izh-WXDaS1fk3NeXpFaR2bt69jsJJ8qZzngyslSi5g_scVNu8hS1u0QzoR_zhoGLsg0dj1jzfRhB1r_fsSOqI5YYfiyXnLGucWOD4Zw.mp4",
        "dt": datetime.datetime(2026, 11, 30, 12, 0, 0, tzinfo=tz),
        "title": "मास्टरस्ट्रोक सिनेमा डायलॉग और एक्शन दृश्य 🎬🔥",
        "caption": (
            "बॉलीवुड का वो दमदार सीन और अनसुने रोचक तथ्य! 🎬🔥\n\n"
            "Follow @Superhit movie Scene and Real fact for daily cinema facts and reels!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodReels #CinemaMoments #ViralReels"
        )
    }
]

print("="*60)
print(f"🚀 SCHEDULING REMAINING 6 VIDEOS ON PAGE 2: Superhit movie Scene and Real fact")
print(f"Page ID: {PAGE_ID}")
print("Schedule: Sat 28 Nov - Mon 30 Nov (6:00 AM & 12:00 PM daily)")
print("="*60)

url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/videos"
scheduled_success = []

for idx, item in enumerate(remaining_plan, 1):
    fpath = item["file"]
    fname = os.path.basename(fpath)
    target_dt = item["dt"]
    ts = int(target_dt.timestamp())
    t_str = target_dt.strftime('%a, %d-%b at %I:%M %p')

    if not os.path.exists(fpath):
        print(f"\n[{idx}/6] File not found: {fpath}")
        continue

    fsize = os.path.getsize(fpath) / (1024 * 1024)
    print(f"\n[{idx}/6] Uploading: {fname} ({fsize:.2f} MB)")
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
print(f"SCHEDULING COMPLETE! {len(scheduled_success)} / {len(remaining_plan)} videos scheduled on Page 2!")
for fn, vid, tm in scheduled_success:
    print(f" • {tm} -> {fn} (ID: {vid})")
print("="*60)
