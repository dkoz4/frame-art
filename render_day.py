"""Render one day's workout as a square, watch-friendly card (1800x1800 PNG).

Usage: python3 -I render_day.py day.json workout-day.png

day.json:
{
  "title": "THU LEGS",
  "subtitle": "Dec 24  ·  Supersets",
  "exercises": [{"tag": "A1", "name": "Belt Squat", "detail": "3 × 8  ·  165 lb"}]
}
"tag" is optional. Fits 1-10 exercises; an empty list draws a rest-day card.
Text is shrunk if needed to stay inside a round watch screen's width.
"""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

day = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2] if len(sys.argv) > 2 else "workout-day.png"
S = 1200  # layout units
K = 1.5   # output pixels per layout unit
# Text colors match render.py (weekly Frame TV schedule); background is pure black for the watch
BG, TXT, MUT, ACC = (0, 0, 0), (236, 238, 241), (150, 156, 166), (232, 120, 60)
img = Image.new("RGB", (int(S * K), int(S * K)), BG)
g = ImageDraw.Draw(img)


def font(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + name, round(size * K))


def line(y, parts, bold, size, max_w):
    """Draw coloured text parts centred on y, shrinking to fit max_w."""
    while True:
        f = font(bold, size)
        w = sum(g.textlength(t, font=f) for t, _ in parts) / K
        if w <= max_w or size <= 24:
            break
        size -= 2
    x = (S - w) / 2
    for t, c in parts:
        g.text((x * K, y * K), t, font=f, fill=c, anchor="lm")
        x += g.textlength(t, font=f) / K


dow, _, session = day["title"].partition(" ")
line(90, [(dow + " ", ACC), (session, TXT)], True, 108, 760)
line(182, [(day.get("subtitle", ""), MUT)], False, 56, 900)
ex = day.get("exercises", [])
if not ex:
    line(620, [("Rest day", TXT)], True, 110, 900)
else:
    top, bottom = 228, 1185
    step = min((bottom - top) / len(ex), 190)
    y = top + (bottom - top - step * len(ex)) / 2
    size = int(min(step * 0.42, 80))
    for e in ex:
        tag = [(e["tag"] + "  ", ACC)] if e.get("tag") else []
        line(y + step * 0.26, tag + [(e["name"], TXT)], True, size, 1120)
        line(y + step * 0.71, [(e["detail"], MUT)], False, size, 1060)
        y += step
img.save(out)
