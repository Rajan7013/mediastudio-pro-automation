import os
import datetime

folder = r"C:\Users\rajan\Downloads\Video"
all_items = os.listdir(folder)

videos = []
for item in all_items:
    path = os.path.join(folder, item)
    if os.path.isfile(path) and item.lower().endswith(('.mp4', '.mkv', '.mov', '.avi')):
        stat = os.stat(path)
        mtime = datetime.datetime.fromtimestamp(stat.st_mtime)
        ctime = datetime.datetime.fromtimestamp(stat.st_ctime)
        size_mb = stat.st_size / (1024 * 1024)
        videos.append({
            "name": item,
            "path": path,
            "size_mb": round(size_mb, 2),
            "mtime": mtime.strftime("%Y-%m-%d %H:%M:%S"),
            "ctime": ctime.strftime("%Y-%m-%d %H:%M:%S")
        })

print(f"Total video files found: {len(videos)}\n")
for i, v in enumerate(videos, 1):
    print(f"{i:2d}. {v['name']} ({v['size_mb']} MB) | Modified: {v['mtime']}")
