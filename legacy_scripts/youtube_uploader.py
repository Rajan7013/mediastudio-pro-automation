import os
import sys
import argparse
import datetime
from dotenv import load_dotenv
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# Automatically load environment variables from .env
load_dotenv()

# Scopes required to upload and manage YouTube videos and playlists
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube"
]

CLIENT_SECRETS_FILE = os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secrets.json")
TOKEN_FILE = "youtube_token.json"

def get_authenticated_service():
    """Authenticates the user and returns the YouTube service instance."""
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CLIENT_SECRETS_FILE):
                print(f"\n[ERROR] '{CLIENT_SECRETS_FILE}' not found!")
                print("Please download client_secrets.json from Google Cloud Console.")
                print("Follow the guide in YOUTUBE_CLIPPING_SOP.md.")
                sys.exit(1)

            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)

def add_video_to_playlist(youtube, video_id, playlist_title):
    """Finds or creates a playlist and adds the uploaded video to it."""
    try:
        # Search existing playlists
        playlists_request = youtube.playlists().list(
            part="snippet",
            mine=True,
            maxResults=50
        )
        playlists_response = playlists_request.execute()

        playlist_id = None
        for pl in playlists_response.get("items", []):
            if pl["snippet"]["title"].strip().lower() == playlist_title.strip().lower():
                playlist_id = pl["id"]
                break

        # Create playlist if it does not exist
        if not playlist_id:
            print(f"Creating new playlist: '{playlist_title}'...")
            new_pl = youtube.playlists().insert(
                part="snippet,status",
                body={
                    "snippet": {
                        "title": playlist_title,
                        "description": "Curated viral shorts & clips"
                    },
                    "status": {"privacyStatus": "public"}
                }
            ).execute()
            playlist_id = new_pl["id"]

        # Insert video into playlist
        youtube.playlistItems().insert(
            part="snippet",
            body={
                "snippet": {
                    "playlistId": playlist_id,
                    "resourceId": {
                        "kind": "youtube#video",
                        "videoId": video_id
                    }
                }
            }
        ).execute()
        print(f"Added video to playlist: '{playlist_title}' (ID: {playlist_id})")

    except Exception as e:
        print(f"[Warning] Could not add to playlist '{playlist_title}': {e}")

def upload_video(args):
    """Uploads video to YouTube with title, description, tags, scheduling, and playlist."""
    if not os.path.exists(args.video):
        print(f"[ERROR] Video file not found: {args.video}")
        sys.exit(1)

    youtube = get_authenticated_service()

    # Determine privacy and schedule status
    privacy_status = args.privacy.lower()
    publish_at = None

    if args.schedule:
        # e.g. "2026-11-25 18:00" -> ISO 8601 UTC string
        try:
            # Parse input date
            dt = datetime.datetime.fromisoformat(args.schedule)
            publish_at = dt.isoformat() + "Z"
            privacy_status = "private"  # Scheduled videos MUST be uploaded as private first
            print(f"Video scheduled to go live at: {publish_at}")
        except Exception as e:
            print(f"[Warning] Invalid schedule format ({e}). Expected YYYY-MM-DDTHH:MM:SS. Uploading as {privacy_status}.")

    tags_list = [t.strip().lstrip("#") for t in args.tags.split(",") if t.strip()]

    body = {
        "snippet": {
            "title": args.title[:100],  # Max 100 characters for YouTube titles
            "description": args.description,
            "tags": tags_list,
            "categoryId": args.category_id,
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False
        }
    }

    if publish_at:
        body["status"]["publishAt"] = publish_at

    media = MediaFileUpload(
        args.video,
        chunksize=1024*1024*4,
        resumable=True,
        mimetype="video/mp4"
    )

    print(f"\n==================================================")
    print(f" Uploading: {args.video}")
    print(f" Title:     {args.title}")
    print(f" Privacy:   {privacy_status}")
    if publish_at:
        print(f" Schedule:  {publish_at}")
    print(f"==================================================")

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f" Upload progress: {int(status.progress() * 100)}%")

    video_id = response.get("id")
    video_url = f"https://youtube.com/shorts/{video_id}"
    print(f"\n>>> UPLOAD SUCCESSFUL! <<<")
    print(f"Video ID:  {video_id}")
    print(f"Short URL: {video_url}")

    if args.playlist:
        add_video_to_playlist(youtube, video_id, args.playlist)

    return video_id

def main():
    parser = argparse.ArgumentParser(description="Upload YouTube Shorts directly via YouTube API v3")
    parser.add_argument("--video", required=True, help="Path to MP4 video file")
    parser.add_argument("--title", required=True, help="YouTube Video Title (under 100 chars)")
    parser.add_argument("--description", default="", help="YouTube Video Description")
    parser.add_argument("--tags", default="Shorts,viral,trending", help="Comma-separated tags")
    default_privacy = os.getenv("DEFAULT_YOUTUBE_PRIVACY", "public")
    default_category = os.getenv("DEFAULT_YOUTUBE_CATEGORY_ID", "27")
    default_playlist = os.getenv("DEFAULT_PLAYLIST_NAME", None)

    parser.add_argument("--category_id", default=default_category, help="Category ID (27 = Education, 24 = Entertainment)")
    parser.add_argument("--privacy", default=default_privacy, choices=["public", "private", "unlisted"], help="Video privacy")
    parser.add_argument("--schedule", default=None, help="Schedule time in ISO format (e.g. 2026-11-25T18:00:00)")
    parser.add_argument("--playlist", default=default_playlist, help="Target Playlist name")

    args = parser.parse_args()
    upload_video(args)

if __name__ == "__main__":
    main()
