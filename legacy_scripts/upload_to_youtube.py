import os
import sys
import argparse
from dotenv import load_dotenv

load_dotenv()

import youtube_uploader

video_path = "reel_shukracharya_sanjeevani.mp4"
title = "जब शिष्यों ने गुरु शुक्राचार्य से तपस्या रोकने को कहा 🔱 | विष्णु पुराण #shorts #vishnupuran"
description = """“तुम कह रहे हो कि मैं अपने सिद्धांतों को बदल दूं?!” 🔱🔥

दैत्य गुरु शुक्राचार्य का अपने शिष्यों को कठोर उत्तर और महादेव शिव के प्रति अटूट निष्ठा।
विष्णु पुराण की अमर गाथा | Watch B.R. Chopra's Vishnu Puran

#vishnupuran #shukracharya #mahadev #shivji #shorts #viralshorts #sanatandharma #hindumythology #reels
"""

if not os.path.exists(video_path):
    print(f"Error: {video_path} not found!")
    sys.exit(1)

args = argparse.Namespace(
    video=video_path,
    title=title,
    description=description,
    tags="vishnupuran,shukracharya,mahadev,shivleela,shorts,viral",
    category_id="27",  # Education
    privacy="public",
    schedule=None,
    playlist="Vishnu Puran Best Scenes"
)

print("="*60)
print("🚀 UPLOADING SHORTS TO YOUTUBE...")
print("="*60)

youtube_uploader.upload_video(args)
