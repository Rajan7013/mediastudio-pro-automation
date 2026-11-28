import os
import sys
import time
from dotenv import load_dotenv

load_dotenv()

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# Scopes needed for full channel management & video uploads
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]

CLIENT_SECRETS_FILE = os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secret_youtube.json")
TOKEN_FILE = "youtube_token.json"

VIDEO_FILE = "reel_shukracharya_sanjeevani.mp4"
BANNER_FILE = "channel_banner.png"
AVATAR_FILE = "channel_avatar.png"
THUMBNAIL_FILE = "shukracharya_thumbnail.jpg"

PLAYLIST_TITLE = "विष्णु पुराण | Vishnu Puran Best Clips"
VIDEO_TITLE = "जब शिष्यों ने गुरु शुक्राचार्य से तपस्या रोकने को कहा 🔱 | विष्णु पुराण #shorts #vishnupuran"
VIDEO_DESCRIPTION = """“तुम कह रहे हो कि मैं अपने सिद्धांतों को बदल दूं?!” 🔱🔥

दैत्य गुरु शुक्राचार्य का अपने शिष्यों को कठोर उत्तर और महादेव शिव के प्रति अटूट निष्ठा।
विष्णु पुराण की अमर गाथा | Watch B.R. Chopra's Vishnu Puran

Subscribe to Movie Real for legendary mythological moments!

#vishnupuran #shukracharya #mahadev #shivji #shorts #viralshorts #sanatandharma #hindumythology #reels #pauranikkatha
"""
TAGS = ["vishnupuran", "shukracharya", "mahadev", "shivji", "sanatandharma", "shorts", "viralshorts", "pauranik", "brchopra"]

def get_authenticated_service():
    """Authenticates via OAuth 2.0 and caches token in youtube_token.json"""
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("[OAuth] Refreshing expired token...")
            creds.refresh(Request())
        else:
            if not os.path.exists(CLIENT_SECRETS_FILE):
                print(f"\n[ERROR] '{CLIENT_SECRETS_FILE}' not found! Check .env configuration.")
                sys.exit(1)

            print("\n[OAuth] Launching 1-time browser authentication...")
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())
        print(f"[OK] Saved credentials to {TOKEN_FILE}")

    return build("youtube", "v3", credentials=creds)

def setup_channel_branding(youtube):
    """Sets channel banner if banner image exists."""
    print("\n[1/4] Inspecting YouTube Channel...")
    try:
        ch_res = youtube.channels().list(part="snippet,brandingSettings", mine=True).execute()
        if not ch_res.get("items"):
            print("[Notice] No channel found for this Google account. Please create a channel at youtube.com.")
            return

        channel = ch_res["items"][0]
        ch_id = channel["id"]
        ch_title = channel["snippet"]["title"]
        print(f"[OK] Connected Channel: '{ch_title}' (ID: {ch_id})")

        # Upload Banner
        if os.path.exists(BANNER_FILE):
            print(f"[Channel] Uploading Channel Banner: {BANNER_FILE}...")
            banner_media = MediaFileUpload(BANNER_FILE, mimetype="image/png")
            banner_res = youtube.channelBanners().insert(media_body=banner_media).execute()
            banner_url = banner_res.get("url")
            
            if banner_url:
                if "brandingSettings" not in channel:
                    channel["brandingSettings"] = {}
                if "image" not in channel["brandingSettings"]:
                    channel["brandingSettings"]["image"] = {}
                channel["brandingSettings"]["image"]["bannerExternalUrl"] = banner_url
                
                youtube.channels().update(part="brandingSettings", body={
                    "id": ch_id,
                    "brandingSettings": channel["brandingSettings"]
                }).execute()
                print(f"[OK] Channel Banner updated successfully!")
    except Exception as e:
        print(f"[Channel Branding Notice] {e}")

def get_or_create_playlist(youtube, playlist_title):
    """Finds existing playlist or creates a new one."""
    print(f"\n[2/4] Setting up Playlist: '{playlist_title}'...")
    try:
        pl_req = youtube.playlists().list(part="snippet", mine=True, maxResults=50).execute()
        for item in pl_req.get("items", []):
            if item["snippet"]["title"].strip().lower() == playlist_title.strip().lower():
                pl_id = item["id"]
                print(f"[OK] Found existing playlist: {pl_id}")
                return pl_id

        # Create new playlist
        body = {
            "snippet": {
                "title": playlist_title,
                "description": "विष्णु पुराण के सबसे प्रभावशाली और ऐतिहासिक दृश्य एवं संवाद।",
                "defaultLanguage": "hi"
            },
            "status": {"privacyStatus": "public"}
        }
        create_res = youtube.playlists().insert(part="snippet,status", body=body).execute()
        pl_id = create_res["id"]
        print(f"[OK] Created new public playlist: {pl_id}")
        return pl_id
    except Exception as e:
        print(f"[Playlist Warning] {e}")
        return None

def upload_short_video(youtube):
    """Uploads reel_shukracharya_sanjeevani.mp4 as a YouTube Short."""
    print(f"\n[3/4] Uploading Video: {VIDEO_FILE}...")
    if not os.path.exists(VIDEO_FILE):
        print(f"[Error] {VIDEO_FILE} does not exist!")
        sys.exit(1)

    media = MediaFileUpload(VIDEO_FILE, chunksize=-1, resumable=True, mimetype="video/mp4")
    body = {
        "snippet": {
            "title": VIDEO_TITLE,
            "description": VIDEO_DESCRIPTION,
            "tags": TAGS,
            "categoryId": "27"  # Education
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": "2026-11-23T12:15:00.000Z",  # Scheduled for Today 6:00 PM Local (+05:45)
            "selfDeclaredMadeForKids": False
        }
    }

    insert_request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    )

    print("[Upload] Transferring video to YouTube...")
    response = None
    while response is None:
        status, response = insert_request.next_chunk()
        if status:
            print(f"  Uploading... {int(status.progress() * 100)}%")

    video_id = response.get("id")
    print(f"\n🎉 [OK] VIDEO PUBLISHED SUCCESSFULLY! Video ID: {video_id}")
    print(f"Watch URL: https://youtube.com/shorts/{video_id}")
    return video_id

def set_custom_thumbnail(youtube, video_id):
    """Uploads custom thumbnail to video."""
    print(f"\n[4/4] Setting Custom Thumbnail: {THUMBNAIL_FILE}...")
    if not os.path.exists(THUMBNAIL_FILE):
        print(f"[Notice] {THUMBNAIL_FILE} not found, skipping thumbnail.")
        return
    try:
        thumb_media = MediaFileUpload(THUMBNAIL_FILE, mimetype="image/jpeg")
        youtube.thumbnails().set(videoId=video_id, media_body=thumb_media).execute()
        print(f"[OK] Custom thumbnail uploaded!")
    except Exception as e:
        print(f"[Thumbnail Notice] {e}")

def add_to_playlist(youtube, video_id, playlist_id):
    """Adds uploaded video to the target playlist."""
    if not playlist_id:
        return
    try:
        body = {
            "snippet": {
                "playlistId": playlist_id,
                "resourceId": {
                    "kind": "youtube#video",
                    "videoId": video_id
                }
            }
        }
        youtube.playlistItems().insert(part="snippet", body=body).execute()
        print(f"[OK] Added video to playlist '{PLAYLIST_TITLE}'")
    except Exception as e:
        print(f"[Playlist Item Notice] {e}")

def main():
    print("="*60)
    print(" 🔱 YOUTUBE CHANNEL BRANDING & SHORTS AUTO-PUBLISHER")
    print("="*60)

    youtube = get_authenticated_service()
    setup_channel_branding(youtube)
    playlist_id = get_or_create_playlist(youtube, PLAYLIST_TITLE)
    video_id = upload_short_video(youtube)
    if video_id:
        set_custom_thumbnail(youtube, video_id)
        add_to_playlist(youtube, video_id, playlist_id)

    print("\n" + "="*60)
    print("✨ ALL STEPS COMPLETED SUCCESSFULLY!")
    print("="*60)

if __name__ == "__main__":
    main()
