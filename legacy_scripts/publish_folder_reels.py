import os
import sys
import argparse
from dotenv import load_dotenv

load_dotenv()

from multi_platform_publisher import upload_facebook_reel

DEFAULT_CAPTIONS = {
    "Full_Clip_Facebook_Edit.mp4": (
        "नाना पाटेकर का रौंगटे खड़े कर देने वाला रूप! 🔥🎬\n\n"
        "वजूद (Wajood) | Nana Patekar Iconic Performance\n\n"
        "Follow @Movie Real for the best Bollywood cinema scenes!\n"
        "#NanaPatekar #Wajood #BollywoodDialogues #MovieReal #ViralReels #ReelsIndia"
    ),
    "Wajood_Facebook_Final-2.mp4": (
        "वजूद का सबसे ऐतिहासिक और दर्दभरा दृश्य | नाना पाटेकर 🔥\n\n"
        "नाना पाटेकर का सर्वश्रेष्ठ अभिनय — वजूद (1998)\n\n"
        "Follow @Movie Real for classic movie masterstrokes!\n"
        "#NanaPatekar #Wajood #MadhuriDixit #BollywoodClassics #MovieReal #ViralVideo"
    )
}

def publish_file(video_path, custom_caption=None):
    if not os.path.exists(video_path):
        print(f"[Error] File not found: {video_path}")
        return None

    filename = os.path.basename(video_path)
    caption = custom_caption or DEFAULT_CAPTIONS.get(filename, (
        f"Classic Cinema Moment | {filename} 🎬🔥\n\n"
        "Follow @Movie Real for iconic movie scenes and powerful dialogues!\n"
        "#MovieReal #Bollywood #ViralReels #CinemaClassics"
    ))

    print("\n" + "="*60)
    print(f"🚀 PUBLISHING: {filename} ({os.path.getsize(video_path)/(1024*1024):.2f} MB)")
    print("="*60)

    video_id = upload_facebook_reel(video_path, caption)
    if video_id:
        print(f"\n🎉 LIVE ON FACEBOOK: https://www.facebook.com/reel/{video_id}")
    return video_id

def main():
    parser = argparse.ArgumentParser(description="Facebook Page One-Click Reel Publisher")
    parser.add_argument("--file", help="Path to video file")
    parser.add_argument("--caption", default=None, help="Custom caption")
    args = parser.parse_args()

    if args.file:
        publish_file(args.file, args.caption)
    else:
        print("Please provide a file with --file <path_to_video>")

if __name__ == "__main__":
    main()
