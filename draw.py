#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news front page (1024x1024 PNG).

Deterministic Pillow drawing: no network, no randomness, no photographs.
Every story on the page was checked on 5 December 2026 against the
reporting named in README.md. Claims by one side are attributed on the
page itself ("Iran says", "US says", "police toll", "officials:").

Run:  python3 draw.py   ->  writes entry.png beside this file.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

CREAM = (246, 241, 227)
PAPER = (255, 253, 247)
NAVY = (20, 33, 61)
INK = (28, 34, 48)
MUTED = (84, 94, 112)
RED = (193, 39, 45)
TEAL = (14, 124, 123)
AMBER = (233, 164, 38)
GREEN = (46, 125, 50)
PURPLE = (94, 63, 146)
SKY = (70, 140, 190)
WHITE = (255, 255, 255)
PALE = (232, 238, 245)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def bold(size):
    return font("DejaVuSans-Bold.ttf", size)


def serif_bold(size):
    return font("DejaVuSerif-Bold.ttf", size)


def block(draw, x, y, lines, fnt, fill, leading):
    """Draw pre-split lines; return the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- icons

def icon_tanker(draw, x, y, scale=1.0):
    """A simple oil tanker: hull, deck boxes, bridge, wake."""
    s = scale
    hull = [(x, y + 34 * s), (x + 150 * s, y + 34 * s),
            (x + 132 * s, y + 58 * s), (x + 18 * s, y + 58 * s)]
    draw.polygon(hull, fill=(214, 84, 60))
    draw.rectangle([x + 14 * s, y + 22 * s, x + 96 * s, y + 34 * s], fill=WHITE)
    draw.rectangle([x + 104 * s, y + 8 * s, x + 132 * s, y + 34 * s], fill=WHITE)
    draw.rectangle([x + 109 * s, y + 13 * s, x + 127 * s, y + 20 * s], fill=NAVY)
    for i in range(3):
        cx = x + (28 + i * 24) * s
        draw.ellipse([cx, y + 25 * s, cx + 10 * s, y + 31 * s], fill=AMBER)
    draw.line([x - 6 * s, y + 66 * s, x + 156 * s, y + 66 * s], fill=WHITE, width=max(2, int(3 * s)))


def icon_mine(draw, cx, cy, r=22):
    for k in range(8):
        a = math.pi * k / 4
        draw.line([cx, cy, cx + (r + 12) * math.cos(a), cy + (r + 12) * math.sin(a)],
                  fill=(40, 44, 54), width=5)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(40, 44, 54))
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)


def icon_burst(draw, cx, cy, r=30):
    pts = []
    for k in range(16):
        a = math.pi * k / 8
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    draw.polygon(pts, fill=AMBER, outline=(214, 120, 30))


def icon_atom(base, cx, cy, r=34):
    """Atom: nucleus plus three orbit rings (rotated ellipse layers)."""
    layer = Image.new("RGBA", (r * 2 + 8, r * 2 + 8), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([4, r - 12, r * 2 + 4, r + 20], outline=SKY + (255,), width=4)
    for angle in (60, 120):
        ring = layer.rotate(angle, resample=Image.BICUBIC)
        base.paste(ring, (int(cx - r - 4), int(cy - r - 4)), ring)
    base.paste(layer, (int(cx - r - 4), int(cy - r - 4)), layer)
    d = ImageDraw.Draw(base)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED)


def icon_flame(draw, cx, cy, h=44):
    draw.polygon([(cx, cy - h), (cx + h * 0.42, cy - h * 0.25),
                  (cx + h * 0.3, cy + h * 0.3), (cx - h * 0.3, cy + h * 0.3),
                  (cx - h * 0.42, cy - h * 0.25)], fill=(232, 106, 32))
    draw.polygon([(cx, cy - h * 0.45), (cx + h * 0.2, cy),
                  (cx - h * 0.2, cy)], fill=AMBER)


def icon_flag_candle(draw, x, y):
    """Ukrainian flag at half-mast beside a memorial candle."""
    draw.line([x, y, x, y + 86], fill=INK, width=5)
    draw.rectangle([x + 3, y + 26, x + 62, y + 42], fill=(52, 110, 190))
    draw.rectangle([x + 3, y + 42, x + 62, y + 58], fill=(245, 197, 48))
    draw.rectangle([x + 78, y + 44, x + 94, y + 86], fill=WHITE, outline=MUTED)
    icon_flame(draw, x + 86, y + 34, h=22)


def icon_helmet(draw, cx, cy):
    draw.pieslice([cx - 36, cy - 30, cx + 36, cy + 34], 180, 360, fill=TEAL)
    draw.rectangle([cx - 44, cy + 2, cx + 44, cy + 12], fill=(10, 94, 93))
    draw.ellipse([cx - 7, cy - 22, cx + 7, cy - 8], fill=WHITE)


def icon_plane(draw, x, y):
    # Side profile: fuselage, swept wing, tail fin, cockpit window.
    draw.polygon([(x, y + 20), (x + 62, y + 12), (x + 92, y + 18),
                  (x + 62, y + 26), (x + 8, y + 28)], fill=SKY, outline=NAVY)
    draw.polygon([(x + 34, y + 24), (x + 58, y + 40), (x + 44, y + 40),
                  (x + 26, y + 27)], fill=(52, 110, 190), outline=NAVY)
    draw.polygon([(x + 4, y + 21), (x - 4, y + 6), (x + 8, y + 8),
                  (x + 14, y + 19)], fill=(52, 110, 190), outline=NAVY)
    draw.ellipse([x + 72, y + 16, x + 82, y + 22], fill=WHITE)
    for i, (dx, dy) in enumerate([(10, 48), (34, 58), (58, 48), (22, 72), (48, 74)]):
        draw.rectangle([x + dx, y + dy, x + dx + 12, y + dy + 9],
                       fill=WHITE, outline=MUTED)


def icon_chip(draw, cx, cy, half=30):
    for k in range(-2, 3):
        off = k * 14
        draw.line([cx + off, cy - half - 12, cx + off, cy - half], fill=NAVY, width=4)
        draw.line([cx + off, cy + half, cx + off, cy + half + 12], fill=NAVY, width=4)
        draw.line([cx - half - 12, cy + off, cx - half, cy + off], fill=NAVY, width=4)
        draw.line([cx + half, cy + off, cx + half + 12, cy + off], fill=NAVY, width=4)
    draw.rectangle([cx - half, cy - half, cx + half, cy + half], fill=PURPLE)
    draw.rectangle([cx - 14, cy - 14, cx + 14, cy + 14], fill=WHITE)


def icon_sun(draw, cx, cy, r=22):
    for k in range(8):
        a = math.pi * k / 4
        draw.line([cx + (r + 4) * math.cos(a), cy + (r + 4) * math.sin(a),
                   cx + (r + 14) * math.cos(a), cy + (r + 14) * math.sin(a)],
                  fill=AMBER, width=5)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=AMBER)


# ---------------------------------------------------------------- layout

def panel(draw, x, y, w, h, bar, kicker):
    draw.rectangle([x, y, x + w, y + h], fill=PAPER, outline=(205, 198, 178), width=2)
    draw.rectangle([x, y, x + w, y + 10], fill=bar)
    draw.text((x + 16, y + 18), kicker, font=bold(17), fill=bar)
    return x + 16, y + 44


def main():
    img = Image.new("RGB", (1024, 1024), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, 1016, 1016], outline=NAVY, width=5)

    # Masthead
    d.text((28, 20), "THE WORLD TODAY", font=serif_bold(54), fill=NAVY)
    d.rectangle([742, 22, 996, 76], fill=RED)
    centered(d, 869, 34, "FRI 4 DEC 2026", bold(27), WHITE)
    d.line([28, 88, 996, 88], fill=NAVY, width=3)
    d.text((28, 96), "FRIDAY 4 DECEMBER 2026  -  THE WORLD'S NEWS IN ONE IMAGE",
           font=bold(21), fill=RED)

    # Lead: Hormuz + Houthi strike
    d.rectangle([24, 128, 1000, 398], fill=NAVY)
    d.text((44, 144), "MIDDLE EAST  -  ENERGY  -  WAR", font=bold(18), fill=AMBER)
    d.text((44, 168), "HORMUZ ON EDGE", font=bold(50), fill=WHITE)
    y = block(d, 44, 228, [
        "Iran says 3 tankers hit mines in the strait.",
        "US says it destroyed a mine-laying",
        "sea drone - its 2nd strike this week.",
    ], sans(24), PALE, 31)
    d.line([44, y + 8, 560, y + 8], fill=AMBER, width=3)
    block(d, 44, y + 18, [
        "Houthi strike in Saudi kills",
        "Syria navy chief + 3 officers",
    ], bold(23), WHITE, 29)
    # Strait sketch on the right of the lead panel
    d.rectangle([600, 150, 976, 376], fill=(24, 62, 96))
    d.polygon([(600, 150), (976, 150), (976, 205), (820, 235), (660, 215), (600, 240)],
              fill=(214, 178, 110))
    d.polygon([(600, 376), (600, 320), (760, 295), (900, 330), (976, 315), (976, 376)],
              fill=(214, 178, 110))
    d.text((628, 158), "IRAN", font=bold(17), fill=NAVY)
    d.text((880, 340), "OMAN", font=bold(17), fill=NAVY)
    d.text((640, 230), "STRAIT OF HORMUZ", font=bold(16), fill=WHITE)
    icon_tanker(d, 640, 262, scale=0.95)
    icon_mine(d, 884, 296, r=16)
    icon_burst(d, 932, 220, r=20)

    # Row A — icons sit right of the body text, clear of the headlines;
    # each sub-block starts where the body block ended, inside the panel.
    x, y = panel(d, 24, 412, 316, 250, RED, "RUSSIA")
    d.text((x, y), "SAROV BLAST", font=bold(30), fill=INK)
    d.text((x, y + 36), "5 DEAD", font=bold(42), fill=RED)
    icon_atom(img, x + 258, y + 112, r=27)
    icon_flame(d, x + 258, y + 162, h=28)
    block(d, x, y + 86, [
        "Gunpowder blast at",
        "nuclear centre's",
        "non-nuclear site.",
        "Officials: radiation",
        "normal.",
    ], sans(19), INK, 22)

    x, y = panel(d, 354, 412, 316, 250, SKY, "UKRAINE - EUROPE")
    d.text((x, y), "KYIV MOURNS", font=bold(30), fill=INK)
    d.text((x, y + 36), "13+ KILLED", font=bold(39), fill=NAVY)
    icon_flag_candle(d, x + 214, y + 90)
    yy = block(d, x, y + 86, [
        "Day of mourning",
        "for civilians killed",
        "in Dec 2-3 strikes.",
    ], sans(19), INK, 22)
    block(d, x, yy + 6, [
        "London & Paris:",
        "Kremlin 'call' is fake",
    ], sans(17), MUTED, 20)

    x, y = panel(d, 684, 412, 316, 250, TEAL, "GAZA - ISRAEL")
    d.text((x, y), "GAZA FORCE", font=bold(30), fill=INK)
    d.text((x, y + 36), "500 TROOPS", font=bold(37), fill=TEAL)
    icon_helmet(d, x + 252, y + 108)
    yy = block(d, x, y + 86, [
        "To enter in 30-60",
        "days; Rafah base.",
    ], sans(19), INK, 22)
    block(d, x, yy + 6, [
        "Eisenkot vows govt",
        "next week; Sunday",
        "mandate deadline",
    ], sans(17), MUTED, 20)

    # Row B
    x, y = panel(d, 24, 674, 316, 248, AMBER, "ASIA-PACIFIC")
    d.text((x, y), "PAPUA UNREST", font=bold(29), fill=INK)
    d.text((x, y + 36), "62 DEAD", font=bold(42), fill=(176, 92, 16))
    yy = block(d, x, y + 86, [
        "Police toll: 69 hurt,",
        "11,111 displaced;",
        "39 in Wamena.",
    ], sans(19), INK, 22)
    block(d, x, yy + 6, [
        "India: surprise rate",
        "hike +0.50 to 6%",
    ], sans(17), MUTED, 20)

    x, y = panel(d, 354, 674, 316, 248, GREEN, "AMERICAS")
    d.text((x, y), "HOME AT LAST", font=bold(29), fill=INK)
    d.text((x, y + 36), "27 MONTHS", font=bold(39), fill=GREEN)
    icon_plane(d, x + 198, y + 96)
    yy = block(d, x, y + 86, [
        "Gonzalez returns to",
        "Venezuela, greeted",
        "by Machado.",
    ], sans(19), INK, 22)
    block(d, x, yy + 6, [
        "Havana: leaflets call",
        "for free elections",
    ], sans(17), MUTED, 20)

    x, y = panel(d, 684, 674, 316, 248, PURPLE, "CHIPS - JOBS")
    d.text((x, y), "CHIP BET", font=bold(30), fill=INK)
    d.text((x, y + 36), "+$100B", font=bold(42), fill=PURPLE)
    icon_chip(d, x + 250, y + 50, half=25)
    yy = block(d, x, y + 86, [
        "TSMC adds $100B in",
        "US, atop $265B plan;",
        "Phoenix phase 5.",
    ], sans(19), INK, 22)
    block(d, x, yy + 6, [
        "US payrolls -6,000;",
        "jobless 4.0%",
    ], sans(17), MUTED, 20)

    # Bottom climate strip
    d.rectangle([24, 932, 1000, 1002], fill=(16, 74, 78))
    icon_sun(d, 62, 967, r=16)
    block(d, 92, 944, ["SYDNEY 41C", "total fire bans"], bold(19), WHITE, 23)
    d.line([330, 944, 330, 990], fill=WHITE, width=2)
    block(d, 348, 944, ["CANADA EMISSIONS PLAN", "new plan + oil pipeline"], bold(19), WHITE, 23)
    d.line([686, 944, 686, 990], fill=WHITE, width=2)
    block(d, 704, 944, ["UN SHIPPING CARBON", "price: no deal to 2029"], bold(19), WHITE, 23)

    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    main()
