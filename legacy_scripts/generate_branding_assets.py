import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def create_channel_avatar(output_path="channel_avatar.png"):
    size = (800, 800)
    img = Image.new("RGBA", size, (15, 15, 25, 255))
    draw = ImageDraw.Draw(img)

    # Outer radiant glow
    for r in range(380, 280, -10):
        alpha = int(255 * (1 - (r - 280) / 100))
        draw.ellipse([400 - r, 400 - r, 400 + r, 400 + r], outline=(255, 170, 0, alpha), width=3)

    # Inner circular background
    draw.ellipse([120, 120, 680, 680], fill=(25, 15, 40, 255), outline=(255, 215, 0, 255), width=8)

    # Central Symbol / Trishul / Chakra representation
    # Draw divine trident (Trishul)
    gold = (255, 215, 0, 255)
    # Center shaft
    draw.rectangle([392, 240, 408, 600], fill=gold)
    # Center blade
    draw.polygon([(400, 190), (385, 260), (415, 260)], fill=gold)
    # Left prongs
    draw.arc([300, 240, 420, 360], start=90, end=270, fill=gold, width=12)
    draw.polygon([(300, 240), (288, 260), (312, 260)], fill=gold)
    # Right prongs
    draw.arc([380, 240, 500, 360], start=270, end=90, fill=gold, width=12)
    draw.polygon([(500, 240), (488, 260), (512, 260)], fill=gold)

    # Bottom branding badge
    draw.rectangle([180, 610, 620, 675], fill=(180, 20, 20, 255))
    
    # Try system fonts
    font_title = None
    for fn in ["arialbd.ttf", "seguisb.ttf", "calibrib.ttf"]:
        try:
            font_title = ImageFont.truetype(fn, 44)
            break
        except:
            pass
    if not font_title:
        font_title = ImageFont.load_default()

    draw.text((400, 642), "MOVIE REAL", font=font_title, fill=(255, 255, 255, 255), anchor="mm")
    img.convert("RGB").save(output_path, "PNG")
    print(f"[OK] Generated Channel Avatar: {output_path} (800x800)")

def create_channel_banner(output_path="channel_banner.png"):
    # YouTube channel banner standard: 2048 x 1152 (Safe zone: center 1546 x 423)
    w, h = 2048, 1152
    img = Image.new("RGBA", (w, h), (10, 10, 18, 255))
    draw = ImageDraw.Draw(img)

    # Dark cinematic mythological background gradient
    for y in range(h):
        ratio = y / h
        r = int(12 + ratio * 30)
        g = int(8 + ratio * 15)
        b = int(24 + ratio * 35)
        draw.line([(0, y), (w, y)], fill=(r, g, b, 255))

    # Safe Zone Guide (Y: 364 to 787)
    # Divine border trim
    draw.line([(250, 390), (1798, 390)], fill=(218, 165, 32, 180), width=4)
    draw.line([(250, 760), (1798, 760)], fill=(218, 165, 32, 180), width=4)

    # Title Fonts
    f_main = None
    f_sub = None
    f_hindi = None
    for fn in ["arialbd.ttf", "seguisb.ttf"]:
        try:
            f_main = ImageFont.truetype(fn, 100)
            f_sub = ImageFont.truetype(fn, 42)
            f_hindi = ImageFont.truetype("Nirmala.ttf", 46)
            break
        except:
            pass
    if not f_main:
        f_main = ImageFont.load_default()
        f_sub = ImageFont.load_default()
        f_hindi = ImageFont.load_default()

    # Main Channel Name
    draw.text((w // 2, 490), "MOVIE REAL", font=f_main, fill=(255, 215, 0, 255), anchor="mm")
    # Hindi Tagline
    draw.text((w // 2, 580), "🔱 पौराणिक गाथाएं एवं महाकाव्य दृश्य 🔱", font=f_hindi, fill=(255, 240, 210, 255), anchor="mm")
    # Sub-header
    draw.text((w // 2, 660), "VISHNU PURAN  •  MAHABHARAT  •  SHIV MAHAPURAN", font=f_sub, fill=(200, 200, 220, 255), anchor="mm")

    img.convert("RGB").save(output_path, "PNG")
    print(f"[OK] Generated Channel Banner: {output_path} (2048x1152)")

def create_video_thumbnail(base_frame="shukracharya_frame.jpg", output_path="shukracharya_thumbnail.jpg"):
    if not os.path.exists(base_frame):
        print(f"[Notice] {base_frame} not found, generating blank thumbnail.")
        img = Image.new("RGB", (1080, 1920), (20, 10, 30))
    else:
        img = Image.open(base_frame).convert("RGBA")

    draw = ImageDraw.Draw(img)
    w, h = img.size

    # Top dramatic badge
    draw.rectangle([0, 0, w, 320], fill=(0, 0, 0, 200))
    
    # Bottom text highlight box
    draw.rectangle([0, 1400, w, 1920], fill=(0, 0, 0, 220))

    f_top = None
    f_punch = None
    for fn in ["NirmalaB.ttf", "Nirmala.ttf", "arialbd.ttf"]:
        try:
            f_top = ImageFont.truetype(fn, 68)
            f_punch = ImageFont.truetype(fn, 76)
            break
        except:
            pass
    if not f_top:
        f_top = ImageFont.load_default()
        f_punch = ImageFont.load_default()

    draw.text((w // 2, 150), "🔱 विष्णु पुराण 🔱", font=f_top, fill=(255, 215, 0, 255), anchor="mm")
    draw.text((w // 2, 1540), "“निर्णय बदल दूं?!”", font=f_punch, fill=(255, 50, 50, 255), anchor="mm")
    draw.text((w // 2, 1680), "गुरु शुक्राचार्य का क्रोध 🔥", font=f_top, fill=(255, 255, 0, 255), anchor="mm")

    img.convert("RGB").save(output_path, "JPEG", quality=95)
    print(f"[OK] Generated Video Thumbnail: {output_path} (1080x1920)")

if __name__ == "__main__":
    create_channel_avatar()
    create_channel_banner()
    create_video_thumbnail()
