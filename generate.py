from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import io

# Config - Matches your actual directory structure
TEMPLATE = Path("template_A.png") 
FONT_REGULAR = Path("fonts/LobsterTwo-Regular.ttf")
BOX = (330, 1160, 620, 185)      # x, y, width, height
COLOR = (153, 62, 10)
MAX_FONT_SIZE = 50
LINE_SPACING = 10

def generate_card_bytes(name: str):
    if not TEMPLATE.exists():
        raise FileNotFoundError(f"Template not found: {TEMPLATE}")
    
    # PIL requires strings, not PosixPath objects
    img = Image.open(str(TEMPLATE)).convert("RGB")
    draw = ImageDraw.Draw(img)
    
    x, y, w, h = BOX
    text = name.strip()
    words = text.split()
    
    # Find best font size
    font_size = MAX_FONT_SIZE
    font = ImageFont.truetype(str(FONT_REGULAR), font_size)
    
    while font_size > 15:
        bbox = draw.textbbox((0, 0), text, font=font)
        if bbox[2] - bbox[0] <= w:
            break
        font_size -= 1
        font = ImageFont.truetype(str(FONT_REGULAR), font_size)
    
    # Split into lines if too long
    if len(words) > 3:
        mid = len(words) // 2
        lines = [" ".join(words[:mid]), " ".join(words[mid:])]
    else:
        lines = [text]
    
    # Draw text
    font = ImageFont.truetype(str(FONT_REGULAR), font_size)
    total_h = 0
    line_data = []
    
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        line_data.append((line, tw, th))
        total_h += th
    
    total_h += LINE_SPACING * (len(lines) - 1)
    ty = y + (h - total_h) // 2   # vertically centered
    
    for line, tw, th in line_data:
        tx = x + (w - tw) // 2     # horizontally centered
        draw.text((tx, ty), line, fill=COLOR, font=font)
        ty += th + LINE_SPACING
    
    # Draw underline
    draw.line((x, ty + 8, x + w, ty + 8), fill=COLOR, width=3)
    
    # Save to bytes
    safe_name = "".join(c for c in name if c.isalnum() or c in " _-&")[:30] or "invitation"
    img_io = io.BytesIO()
    img.save(img_io, "PNG", optimize=True)
    img_io.seek(0)
    
    return img_io, f"{safe_name}.png"
