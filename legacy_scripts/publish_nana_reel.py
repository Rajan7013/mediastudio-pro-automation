import os
import sys
from dotenv import load_dotenv

load_dotenv()

from multi_platform_publisher import upload_facebook_reel

video_file = r"C:\Users\rajan\Downloads\Video\Nana_Patekar_Facebook_58s.mp4"
caption = (
    "नाना पाटेकर का रौंगटे खड़े कर देने वाला डायलॉग! 🔥🎬\n\n"
    "फिल्म: वजूद (Wajood) | Nana Patekar Iconic Powerful Performance\n\n"
    "Follow @Movie Real for timeless Bollywood dialogues and cinema moments!\n"
    "#NanaPatekar #Wajood #BollywoodDialogues #MovieReal #ViralReels #CinematicScenes #ReelsIndia"
)

if not os.path.exists(video_file):
    print(f"[Error] Video file not found: {video_file}")
    sys.exit(1)

print("="*60)
print("🚀 PUBLISHING NANA PATEKAR REEL TO FACEBOOK (Movie Real)")
print(f"File: {video_file} ({os.path.getsize(video_file) / (1024*1024):.2f} MB)")
print("="*60)

res = upload_facebook_reel(video_file, caption)

if res:
    print("\n" + "="*60)
    print(f"🎉 SUCCESS! Reel is LIVE on Facebook Page 'Movie Real'!")
    print(f"Reel Video ID: {res}")
    print(f"Watch URL: https://www.facebook.com/reel/{res}")
    print("="*60)
else:
    print("\n[Error] Facebook upload failed.")
