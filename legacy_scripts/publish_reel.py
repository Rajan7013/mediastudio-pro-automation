import os
import sys
from dotenv import load_dotenv

load_dotenv()

from multi_platform_publisher import upload_facebook_reel

video_file = "reel_shukracharya_sanjeevani.mp4"
title = "जब शिष्यों ने गुरु शुक्राचार्य से तपस्या रोकने को कहा 🔱 | विष्णु पुराण"
caption = (
    "“तुम कह रहे हो कि मैं अपने सिद्धांतों को बदल दूं?!” 🔱🔥\n\n"
    "दैत्य गुरु शुक्राचार्य का अपने शिष्यों को कठोर उत्तर और महादेव शिव के प्रति अटूट निष्ठा।\n\n"
    "Follow @Movie Real for legendary mythological moments!\n"
    "#VishnuPuran #GuruShukracharya #Mahadev #MovieReal #ViralReels #Bhakti #Shorts"
)

if not os.path.exists(video_file):
    print(f"[Error] {video_file} not found!")
    sys.exit(1)

print("="*60)
print(f"🚀 AUTO-PUBLISHING REEL TO FACEBOOK PAGE (Movie Real)")
print("="*60)

res = upload_facebook_reel(video_file, caption)

if res:
    print("\n" + "="*60)
    print(f"🎉 SUCCESS! Reel is live on Facebook Page! Reel Video ID: {res}")
    print("="*60)
else:
    print("\n[Notice] Facebook upload failed or needs token check.")
