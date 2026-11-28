import os
import sys
import datetime
import subprocess
from PIL import Image, ImageDraw, ImageFont
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]

TOKEN_FILE = "youtube_token.json"
PLAYLIST_ID = "PLDRQWCVGVkEs"

creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
youtube = build("youtube", "v3", credentials=creds)

tz = datetime.timezone(datetime.timedelta(hours=5, minutes=45))

# Pipeline of cinema clips to upload and schedule
cinema_pipeline = [
    {
        "file": r"C:\Users\rajan\Downloads\Video\Nana_Patekar_Facebook_58s.mp4",
        "title": "नाना पाटेकर का रौंगटे खड़े कर देने वाला डायलॉग! 🔥🎬 | #shorts #viral",
        "dt": datetime.datetime(2026, 11, 26, 6, 0, 0, tzinfo=tz),
        "desc": (
            "नाना पाटेकर का रौंगटे खड़े कर देने वाला अभिनय और दमदार संवाद! 🔥🎬\n\n"
            "Subscribe to Movie Real for classic Bollywood scenes and cinema moments!\n"
            "#NanaPatekar #Wajood #BollywoodDialogues #MovieReal #Shorts #YouTubeShorts #ViralVideo"
        ),
        "tags": ["NanaPatekar", "Wajood", "BollywoodDialogues", "MovieReal", "Shorts", "ViralShorts"],
        "badge_text": "नाना पाटेकर का क्रोध 🔥"
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Full_Clip_Facebook_Edit.mp4",
        "title": "नाना पाटेकर का विस्फोटक रूप | वजूद विशेष 🎭🔥 | #shorts",
        "dt": datetime.datetime(2026, 11, 26, 12, 0, 0, tzinfo=tz),
        "desc": (
            "फिल्म वजूद का वो ऐतिहासिक सीन जिसने सिनेमा में तहलका मचा दिया था! 🎭🔥\n\n"
            "Subscribe to Movie Real for timeless cinema masterstrokes!\n"
            "#NanaPatekar #Wajood #BollywoodClassics #MovieReal #Shorts #YouTubeShorts"
        ),
        "tags": ["NanaPatekar", "Wajood", "Shorts", "YouTubeShorts", "MovieReal"],
        "badge_text": "वजूद का वो सीन! 🎭"
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Facebook.mp4",
        "title": "बॉलीवुड का सदाबहार और धमाकेदार दृश्य 🎬✨ | #shorts #viral",
        "dt": datetime.datetime(2026, 11, 27, 6, 0, 0, tzinfo=tz),
        "desc": (
            "बॉलीवुड का ऐसा सीन जिसे देखकर हर कोई तालियां बजाने लगे! 🎬✨\n\n"
            "Subscribe to Movie Real for the best movie scenes & backstage facts!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodScenes #MovieReal #Shorts"
        ),
        "tags": ["Bollywood", "CinemaScenes", "MovieReal", "Shorts", "Viral"],
        "badge_text": "धमाकेदार सीन! 🎬"
    },
    {
        "file": r"C:\Users\rajan\Downloads\Video\Facebook_2.mp4",
        "title": "दमदार अभिनय और यादगार सिनेमा पल 🎭🔥 | #shorts",
        "dt": datetime.datetime(2026, 11, 27, 12, 0, 0, tzinfo=tz),
        "desc": (
            "सिनेमा का वो दृश्य जो हमेशा याद रहता है! 🎭🔥\n\n"
            "Subscribe to Movie Real for iconic Bollywood dialogues & facts!\n"
            "#SuperhitMovieScene #RealFacts #BollywoodClassics #MovieReal #Shorts"
        ),
        "tags": ["BollywoodClassics", "MovieReal", "Shorts", "YouTubeShorts"],
        "badge_text": "यादगार पल 🔥"
    }
]

def make_thumbnail(video_path, badge_text, out_thumb="temp_thumb.jpg"):
    # Extract frame at 5s
    subprocess.run(["ffmpeg", "-y", "-ss", "00:00:05", "-i", video_path, "-vframes", "1", "-q:v", "2", out_thumb], capture_output=True)
    if os.path.exists(out_thumb):
        try:
            im = Image.open(out_thumb).convert("RGBA")
            draw = ImageDraw.Draw(im)
            w, h = im.size
            draw.rectangle([0, h - 350, w, h], fill=(0, 0, 0, 210))
            f = ImageFont.load_default()
            for fn in ["NirmalaB.ttf", "arialbd.ttf"]:
                try:
                    f = ImageFont.truetype(fn, 56)
                    break
                except:
                    pass
            draw.text((w // 2, h - 180), badge_text, font=f, fill=(255, 220, 0, 255), anchor="mm")
            im.convert("RGB").save(out_thumb, "JPEG", quality=95)
            return out_thumb
        except:
            return out_thumb
    return None

print("="*60)
print("🚀 RUNNING YOUTUBE SHORTS PIPELINE WITH PLAYLIST & THUMBNAILS")
print(f"Target Playlist: {PLAYLIST_ID}")
print("="*60)

uploaded = []

for idx, item in enumerate(cinema_pipeline, 1):
    fpath = item["file"]
    fname = os.path.basename(fpath)
    target_dt = item["dt"]
    utc_iso = target_dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    time_str = target_dt.strftime('%A, %d %B %Y at %I:%M %p')

    if not os.path.exists(fpath):
        print(f"\n[{idx}] File not found: {fpath}")
        continue

    print(f"\n[{idx}/{len(cinema_pipeline)}] Uploading: {fname}")
    print(f"     Schedule: {time_str} (UTC: {utc_iso})")

    try:
        media = MediaFileUpload(fpath, chunksize=-1, resumable=True, mimetype="video/mp4")
        body = {
            "snippet": {
                "title": item["title"],
                "description": item["desc"],
                "tags": item["tags"],
                "categoryId": "24"
            },
            "status": {
                "privacyStatus": "private",
                "publishAt": utc_iso,
                "selfDeclaredMadeForKids": False
            }
        }

        insert_req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
        res = None
        while res is None:
            status, res = insert_req.next_chunk()

        vid = res.get("id")
        print(f"     🎉 Uploaded Video ID: {vid}")

        # Set custom thumbnail
        thumb_file = f"thumb_{idx}.jpg"
        if make_thumbnail(fpath, item["badge_text"], thumb_file):
            try:
                t_media = MediaFileUpload(thumb_file, mimetype="image/jpeg")
                youtube.thumbnails().set(videoId=vid, media_body=t_media).execute()
                print(f"     [OK] Custom thumbnail uploaded!")
            except Exception as te:
                print(f"     [Thumbnail Note] {te}")

        # Add to playlist
        try:
            pl_item = {
                "snippet": {
                    "playlistId": PLAYLIST_ID,
                    "resourceId": {"kind": "youtube#video", "videoId": vid}
                }
            }
            youtube.playlistItems().insert(part="snippet", body=pl_item).execute()
            print(f"     [OK] Added to playlist {PLAYLIST_ID}")
        except Exception as pe:
            print(f"     [Playlist Note] {pe}")

        uploaded.append((fname, vid, time_str))

    except Exception as e:
        print(f"     [Upload Error] {e}")
        if "quotaExceeded" in str(e):
            print("\n⚠️ YouTube daily quota reached for today! Meta/Google will reset the quota at midnight PT.")
            break

print("\n" + "="*60)
print(f"PIPELINE RUN COMPLETE! Uploaded & Scheduled: {len(uploaded)} videos")
for fn, vid, tm in uploaded:
    print(f" • {fn} -> https://youtube.com/shorts/{vid} (Goes live on {tm})")
print("="*60)
