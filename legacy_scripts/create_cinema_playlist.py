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

playlist_title = "Superhit Movie Scenes & Real Facts | सुपरहिट मूवी सीन्स 🎬"
playlist_desc = "बॉलीवुड के सबसे ऐतिहासिक और यादगार दृश्य, धमाकेदार संवाद और पर्दे के पीछे के अनसुने रोचक तथ्य।"

body = {
    "snippet": {
        "title": playlist_title,
        "description": playlist_desc,
        "defaultLanguage": "hi"
    },
    "status": {
        "privacyStatus": "public"
    }
}

pl = youtube.playlists().insert(part="snippet,status", body=body).execute()
print(f"🎉 Created Playlist: {pl['snippet']['title']}")
print(f"Playlist ID: {pl['id']}")
print(f"Playlist URL: https://www.youtube.com/playlist?list={pl['id']}")
