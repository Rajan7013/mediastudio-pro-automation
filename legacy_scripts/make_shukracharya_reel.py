import os
import sys
import json
import subprocess
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# VIRAL CLIP CONFIGURATION (Vishnu Puran)
# ==========================================
VIDEO_URL = "https://youtu.be/cxWS3ry-fRk"
START_TIME = "00:01:20.00"
END_TIME = "00:02:03.50"
CLIP_DURATION = 43.5

BANNER_TAG = "🔱 VISHNU PURAN"
BANNER_TITLE = "GURU SHUKRACHARYA KA KRODH"
BANNER_SUB = "“मैं अपने सिद्धांत नहीं बदल सकता!”"

OUTPUT_RAW_CLIP = "raw_shukracharya_clip.mp4"
OUTPUT_FINAL_REEL = "reel_shukracharya_sanjeevani.mp4"

# Subtitle events with millisecond synchronization
# Active highlight: Yellow (\c&H0000FFFF&), Inactive: White (\c&H00FFFFFF&)
SUBTITLE_CHUNKS = [
    ("00:00:00.00", "00:00:03.50", "गुरुदेव आप इस अनुष्ठान को स्थगित कर दीजिए।"),
    ("00:00:03.80", "00:00:06.50", "आप इस कठोर अनुष्ठान का निर्णय बदल दें।"),
    ("00:00:06.80", "00:00:09.50", "निर्णय बदल दूं?! जानते हो तुम क्या कह रहे हो?"),
    ("00:00:10.00", "00:00:13.80", "तुम यह नहीं कह रहे कि मैं अपना निर्णय बदल दूं..."),
    ("00:00:14.20", "00:00:17.50", "तुम यह कह रहे हो कि मैं अपने जीवन का नियम बदल दूं!"),
    ("00:00:18.00", "00:00:22.00", "मैं अपने सिद्धांतों को बदल दूं!"),
    ("00:00:22.50", "00:00:28.00", "तुम यह कह रहे हो कि मैं शिव शंकर को दिया वचन तोड़ दूं!"),
    ("00:00:28.50", "00:00:33.00", "तुम मेरे पास विनती लेकर नहीं आए हो..."),
    ("00:00:33.50", "00:00:38.50", "अपने गुरु के लिए अपमान की योजना लेकर आए हो!")
]

def generate_ass_subtitles(ass_path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: BannerTag,Segoe UI,36,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,2,0,1,0,0,2,30,30,1750,1
Style: BannerTitle,Segoe UI,54,&H0000FFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,3,2,2,30,30,1670,1
Style: BannerSub,Segoe UI,40,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,2,1,2,30,30,1600,1
Style: DefaultDialogue,Nirmala UI,56,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,4,2,2,40,40,320,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    # Total duration formatted for ASS: 0:00:43.50
    total_time_str = "0:00:43.50"
    
    # Static Banners
    lines = [
        f"Dialogue: 1,0:00:00.00,{total_time_str},BannerTag,,0,0,0,,{{\\b1\\c&H0045FF&}}{BANNER_TAG}{{\\r}}",
        f"Dialogue: 1,0:00:00.00,{total_time_str},BannerTitle,,0,0,0,,{{\\b1\\c&H00D7FF&}}{BANNER_TITLE}{{\\r}}",
        f"Dialogue: 1,0:00:00.00,{total_time_str},BannerSub,,0,0,0,,{{\\i1\\c&HFFFFFF&}}{BANNER_SUB}{{\\r}}"
    ]
    
    # Dialogue Subtitles
    for start, end, text in SUBTITLE_CHUNKS:
        # Convert 00:00:00.00 to 0:00:00.00
        s = start[1:] if start.startswith("0") and len(start.split(':')[0]) > 1 else start
        e = end[1:] if end.startswith("0") and len(end.split(':')[0]) > 1 else end
        # Format text with yellow highlight on primary phrase
        formatted_text = f"{{\\c&H0000FFFF&}}{text}{{\\r}}"
        lines.append(f"Dialogue: 0,{s},{e},DefaultDialogue,,0,0,0,,{formatted_text}")

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(lines) + "\n")
    print(f"[OK] Generated ASS subtitle file: {ass_path}")

def run_step(cmd_desc, cmd_args):
    print(f"\n--> {cmd_desc}...")
    res = subprocess.run(cmd_args, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[ERROR] Failed: {cmd_desc}\n{res.stderr}")
        sys.exit(1)
    print(f"[OK] Completed: {cmd_desc}")

def main():
    print("="*60)
    print(" 🔱 VISHNU PURAN: GURU SHUKRACHARYA VIRAL REEL GENERATOR")
    print("="*60)

    # Step 1: Download exact lossless section via yt-dlp
    actual_raw_clip = None
    for cand in [OUTPUT_RAW_CLIP, f"{OUTPUT_RAW_CLIP}.mkv", f"{OUTPUT_RAW_CLIP}.webm"]:
        if os.path.exists(cand) and os.path.getsize(cand) > 1000000:
            actual_raw_clip = cand
            print(f"[OK] Found existing downloaded clip: {actual_raw_clip}")
            break

    if not actual_raw_clip:
        print(f"\n[1/4] Downloading section ({START_TIME} to {END_TIME})...")
        dl_cmd = [
            "yt-dlp",
            "--download-sections", f"*{START_TIME}-{END_TIME}",
            "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
            "--merge-output-format", "mp4",
            "--force-keyframes-at-cuts",
            "-o", OUTPUT_RAW_CLIP,
            "--force-overwrites",
            VIDEO_URL
        ]
        run_step("Downloading raw high-quality section", dl_cmd)
        actual_raw_clip = OUTPUT_RAW_CLIP if os.path.exists(OUTPUT_RAW_CLIP) else f"{OUTPUT_RAW_CLIP}.mkv"

    # Step 2: Generate subtitles and overlay
    ass_file = "shukracharya_subtitles.ass"
    generate_ass_subtitles(ass_file)

    # Step 3: FFMPEG Filter graph for 9:16 Vertical Video + Top Banner + Subtitles
    print("\n[3/4] Rendering 9:16 Vertical Video with ASS Subtitles & Banners...")
    ass_escaped = ass_file.replace(":", "\\:").replace("\\", "/")
    
    # FFMPEG Command
    filter_complex = (
        f"[0:v]crop=w=ih*9/16:h=ih:x=(iw-ow)/2:y=0,scale=1080:1920,setsar=1,"
        f"drawbox=y=0:w=iw:h=380:color=black@0.65:t=fill,"
        f"subtitles='{ass_escaped}'[v]"
    )
    
    render_cmd = [
        "ffmpeg", "-y",
        "-i", actual_raw_clip,
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-map", "0:a",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-c:a", "aac",
        "-b:a", "192k",
        "-af", "loudnorm=I=-14:LRA=7:TP=-1.5",
        OUTPUT_FINAL_REEL
    ]
    run_step("Rendering final Reel", render_cmd)

    print("\n" + "="*60)
    print(f"🎉 SUCCESS! Final Reel created: {OUTPUT_FINAL_REEL}")
    print(f"To upload to YouTube and Facebook, run: python multi_platform_publisher.py --video {OUTPUT_FINAL_REEL}")
    print("="*60)

if __name__ == "__main__":
    main()
