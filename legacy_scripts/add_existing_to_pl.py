from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]

TOKEN_FILE = "youtube_token.json"
creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
youtube = build("youtube", "v3", credentials=creds)

playlist_id = "PLDRQWCVGVkEs"
vids = ["8r3p2jPot68", "gTRYVQxBya0", "L0DTEwzZT3w", "yigMXh9l5KA"]

for v in vids:
    try:
        body = {
            "snippet": {
                "playlistId": playlist_id,
                "resourceId": {
                    "kind": "youtube#video",
                    "videoId": v
                }
            }
        }
        youtube.playlistItems().insert(part="snippet", body=body).execute()
        print(f"[OK] Added video {v} to playlist {playlist_id}")
    except Exception as e:
        print(f"[Warning] {v}: {e}")
