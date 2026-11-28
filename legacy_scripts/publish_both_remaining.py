import os
import sys
import time
from dotenv import load_dotenv

load_dotenv()

from multi_platform_publisher import upload_facebook_reel

videos_to_publish = [
    {
        "path": r"C:\Users\rajan\Downloads\Video\Full_Clip_Facebook_Edit.mp4",
        "caption": (
            "नाना पाटेकर का रौंगटे खड़े कर देने वाला रूप! 🔥🎬\n\n"
            "वजूद (Wajood) | Nana Patekar Iconic Explosive Monologue\n\n"
            "Follow @Movie Real for timeless Bollywood cinema masterstrokes!\n"
            "#NanaPatekar #Wajood #BollywoodDialogues #MovieReal #ViralReels #ReelsIndia #ClassicCinema"
        )
    },
    {
        "path": r"C:\Users\rajan\Downloads\Video\Wajood_Facebook_Final-2.mp4",
        "caption": (
            "वजूद (1998) का सबसे ऐतिहासिक और भावुक दृश्य | नाना पाटेकर 🔥🎭\n\n"
            "सिनेमा इतिहास का वह अभिनय जिसे कभी भुलाया नहीं जा सकता!\n\n"
            "Follow @Movie Real for full classic cinema moments and iconic scenes!\n"
            "#NanaPatekar #Wajood #MadhuriDixit #BollywoodClassics #MovieReal #ViralVideo #HindiCinema"
        )
    }
]

print("="*60)
print("🚀 BATCH PUBLISHING BOTH VIDEOS TO FACEBOOK PAGE (Movie Real)")
print("="*60)

published = []

for idx, item in enumerate(videos_to_publish, 1):
    file_path = item["path"]
    filename = os.path.basename(file_path)
    
    if not os.path.exists(file_path):
        print(f"\n[Warning] File not found: {file_path}")
        continue

    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    print(f"\n[{idx}/2] Uploading: {filename} ({file_size_mb:.2f} MB)...")
    
    video_id = upload_facebook_reel(file_path, item["caption"])
    if video_id:
        print(f"🎉 SUCCESS! Live URL: https://www.facebook.com/reel/{video_id}")
        published.append((filename, video_id))
    else:
        print(f"[Error] Failed to publish {filename}")
    
    # Small pause between uploads to allow Meta API ingestion
    if idx < len(videos_to_publish):
        time.sleep(3)

print("\n" + "="*60)
print(f"BATCH PUBLISH COMPLETE! Total Published: {len(published)} / {len(videos_to_publish)}")
for fn, vid in published:
    print(f" • {fn} -> https://www.facebook.com/reel/{vid}")
print("="*60)
