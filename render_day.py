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
TEAL, WHITE, GOLD = "#5EEAD4", "#FFFFFF", "#FCD34D"
img = Image.new("RGB", (int(S * K), int(S * K)), "#000000")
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


line(105, [(day["title"], TEAL)], True, 92, 640)
line(192, [(day.get("subtitle", ""), WHITE)], False, 48, 800)
ex = day.get("exercises", [])
if not ex:
    line(620, [("Rest day", WHITE)], True, 110, 900)
else:
    top, bottom = 250, 1150
    step = min((bottom - top) / len(ex), 190)
    y = top + (bottom - top - step * len(ex)) / 2
    size = int(min(step * 0.36, 60))
    for e in ex:
        tag = [(e["tag"] + "  ", TEAL)] if e.get("tag") else []
        line(y + step * 0.27, tag + [(e["name"], WHITE)], True, size, 960)
        line(y + step * 0.70, [(e["detail"], GOLD)], False, size, 860)
        y += step
img.save(out)
