#!/usr/bin/env python3
"""Generate print.png and demo.gif (PIL only, offline, deterministic).

Draws the real UI metaphor: a night schedule grid, one row per telescope,
18:00-06:00, session blocks in the accent #38bdf8.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ACCENT = (56, 189, 248)      # #38bdf8
ACCENT2 = (129, 140, 248)    # indigo companion
ROWS = [
    ("Cassegrain 40cm", [(120, 240, "M42"), (240, 330, "Saturn"),
                         (330, 480, "Andromeda")]),
    ("Dobsonian 30cm", [(330, 450, "Omega Cen."), (450, 540, "Eta Carinae"),
                        (660, 720, "Venus")]),
    ("Refractor 15cm", [(60, 150, "Double Cluster"), (180, 270, "Pleiades")]),
]


def font(size, bold=False):
    path = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def frame(t=0.0):
    W, H = 1200, 750
    img = Image.new("RGB", (W, H), (3, 11, 22))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(H):
        d.line([(0, y), (W, y)],
               fill=(3 + int(6 * y / H), 11 + int(16 * y / H),
                     22 + int(28 * y / H)))
    d.ellipse([-200, -240, 440, 300], fill=ACCENT + (52,))
    d.ellipse([840, 430, 1380, 920], fill=ACCENT2 + (42,))
    # stars
    for i in range(90):
        x = (i * 137) % W
        y = (i * 89) % 420
        r = 2 if i % 5 else 3
        d.ellipse([x, y, x + r, y + r], fill=(220, 240, 255, 150))
    # top bar pills
    d.rounded_rectangle([48, 36, 620, 92], 28, fill=(255, 255, 255, 18),
                        outline=ACCENT + (110,))
    d.text((72, 50), "ARA 1470 · Observatory Scheduler",
           font=font(25, True), fill=(234, 246, 255))
    for i, lab in enumerate(["EN", "PT", "ES"]):
        x = 930 + i * 72
        d.rounded_rectangle([x, 36, x + 60, 92], 28,
                            fill=ACCENT if i == 0 else (255, 255, 255, 20))
        d.text((x + 14, 52), lab, font=font(20, True),
               fill=(4, 16, 31) if i == 0 else (220, 240, 250))
    d.text((52, 118), "Night schedule grid · 18:00–06:00",
           font=font(30, True), fill=(240, 250, 255))
    # grid panel
    d.rounded_rectangle([48, 180, 1152, 560], 32, fill=(255, 255, 255, 14),
                        outline=ACCENT + (90,), width=2)
    left, width = 300, 790
    for hour in range(13):
        x = left + width * hour / 12
        d.line([(x, 222), (x, 520)], fill=(30, 58, 82, 255), width=1)
        if hour % 2 == 0:
            label = f"{(18 + hour) % 24:02d}:00"
            d.text((x - 24, 196), label, font=font(15), fill=(125, 211, 252))
    reveal = 0.25 + 0.75 * t
    for i, (name, blocks) in enumerate(ROWS):
        y = 240 + i * 96
        d.text((76, y + 22), name, font=font(19, True), fill=(186, 230, 253))
        d.rounded_rectangle([left, y, left + width, y + 64], 14,
                            fill=(10, 34, 56, 255))
        for start, end, label in blocks:
            x0 = left + width * start / 720
            x1 = left + width * end / 720
            x1 = x0 + (x1 - x0) * reveal
            if x1 - x0 < 8:
                continue
            d.rounded_rectangle([x0, y + 8, x1, y + 56], 10,
                                fill=ACCENT + (225,))
            if x1 - x0 > 86:
                d.text((x0 + 10, y + 21), label, font=font(16, True),
                       fill=(4, 16, 31))
    # KPI cards
    cards = [("SESSIONS", "8"), ("TOTAL HOURS", "13.5 h"),
             ("UTILIZATION", "37.5%"), ("REJECTED", "3")]
    for i, (lab, val) in enumerate(cards):
        x = 48 + i * 282
        d.rounded_rectangle([x, 588, x + 258, 700], 26,
                            fill=(255, 255, 255, 16),
                            outline=ACCENT + (80,))
        d.text((x + 24, 606), lab, font=font(17, True), fill=ACCENT)
        d.text((x + 24, 634), val, font=font(38, True), fill=(255, 255, 255))
    return img


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    frame(1.0).save(os.path.join(ROOT, "assets", "print.png"))
    frames = [frame(i / 11) for i in range(12)]
    frames[0].save(os.path.join(ROOT, "assets", "demo.gif"), save_all=True,
                   append_images=frames[1:], duration=140, loop=0)
    print("assets ok")


if __name__ == "__main__":
    main()
