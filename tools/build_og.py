import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
INK = (0, 0, 0)
INK_SOFT = (26, 26, 26)
ACCENT = (39, 110, 241)
WHITE = (255, 255, 255)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "og-cover.png"
OUT_NEXT = ROOT / "next" / "public" / "assets" / "img" / "og-cover.png"

FONT_DIR = ROOT / "assets" / "fonts"
BOLD = 700
REGULAR = 400


def font_latin():
    catatan = json.loads((FONT_DIR / "sumber.json").read_text(encoding="utf-8"))
    nama = next(e["nama"] for e in catatan["berkas"] if e["subset"] == "latin")
    return FONT_DIR / nama


def load(tebal, size):
    font = ImageFont.truetype(str(font_latin()), size)
    font.set_variation_by_axes([tebal])
    return font


def main():
    img = Image.new("RGB", (W, H), INK)
    draw = ImageDraw.Draw(img, "RGBA")

    for y in range(H):
        t = y / (H - 1)
        colour = tuple(int(INK[i] + (INK_SOFT[i] - INK[i]) * t) for i in range(3))
        draw.line([(0, y), (W, y)], fill=colour)

    for x in range(0, W, 80):
        draw.line([(x, 0), (x, H)], fill=(255, 255, 255, 18), width=1)
    for y in range(0, H, 80):
        draw.line([(0, y), (W, y)], fill=(255, 255, 255, 18), width=1)

    draw.line([(-20, 600), (240, 556), (470, 602), (720, 516), (980, 556), (1220, 492)],
              fill=(39, 110, 241, 255), width=10, joint="curve")
    for cx, cy, r in ((240, 556, 12), (720, 516, 16), (1180, 500, 10)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT)
    draw.ellipse([720 - 34, 516 - 34, 720 + 34, 516 + 34], outline=(255, 255, 255, 120), width=3)

    draw.rounded_rectangle([80, 74, 158, 152], radius=24, fill=WHITE)
    draw.text((119, 113), "H", font=load(BOLD, 52), fill=INK, anchor="mm")

    draw.text((180, 113), "hendrokuswantoro.com", font=load(REGULAR, 26), fill=(255, 255, 255, 220), anchor="lm")

    draw.text((80, 250), "Hendro Kuswantoro", font=load(BOLD, 84), fill=WHITE)
    draw.text((80, 350), "Spatial Data & Systems Architect", font=load(BOLD, 38), fill=ACCENT)
    draw.text((80, 420), "Maps, map apps, and satellite data.",
              font=load(REGULAR, 30), fill=(255, 255, 255, 225))

    for tujuan in (OUT, OUT_NEXT):
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        img.save(tujuan, "PNG", optimize=True)
        print("wrote", tujuan, img.size)


if __name__ == "__main__":
    main()
