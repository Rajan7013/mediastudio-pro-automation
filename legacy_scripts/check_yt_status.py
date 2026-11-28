import os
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

# List playlists
pl_res = youtube.playlists().list(part="snippet", mine=True, maxResults=50).execute()
print("Existing Playlists:")
for item in pl_res.get("items", []):
    print(f" - {item['snippet']['title']} (ID: {item['id']})")

# List recent uploads
ch_res = youtube.channels().list(part="contentDetails", mine=True).execute()
uploads_id = ch_res["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
print(f"\nUploads Playlist ID: {uploads_id}")

playlist_items = youtube.playlistItems().list(part="snippet", playlistId=uploads_id, maxResults=50).execute()
print(f"Recent uploaded videos ({len(playlist_items.get('items', []))}):")
for item in playlist_items.get("items", []):
    print(f" • {item['snippet']['title']} (Video ID: {item['snippet']['resourceId']['videoId']})")
