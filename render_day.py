"""Render one day's workout as a watch-friendly card (PNG, 1800 px wide).

Usage: python3 -I render_day.py day.json workout-day.png

day.json:
{
  "title": "THU LEGS",
  "subtitle": "Dec 24  ·  Supersets",
  "exercises": [{"tag": "A1", "name": "Belt Squat", "detail": "3 × 8  ·  165 lb"}]
}
"tag" is optional. Fits 1-10 exercises; an empty list draws a rest-day card.
Text size is fixed and the card grows taller with more exercises; only a line
too wide for the card is shrunk.
"""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

day = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2] if len(sys.argv) > 2 else "workout-day.png"
S = 1200  # card width in layout units
K = 1.5   # output pixels per layout unit
# Text colors match render.py (weekly Frame TV schedule); background is pure black for the watch
BG, TXT, MUT, ACC = (0, 0, 0), (236, 238, 241), (150, 156, 166), (232, 120, 60)
TOP, STEP, SIZE = 288, 200, 84  # header height, height per exercise, text size
ex = day.get("exercises", [])
H = max(S, TOP + STEP * len(ex) + 20)
img = Image.new("RGB", (int(S * K), int(H * K)), BG)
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
line(112, [(dow + " ", ACC), (session, TXT)], True, 134, 1000)
line(226, [(day.get("subtitle", ""), MUT)], False, 70, 1080)
if not ex:
    line(620, [("Rest day", TXT)], True, 110, 900)
y = TOP + (H - 20 - TOP - STEP * len(ex)) / 2
for e in ex:
    tag = [(e["tag"] + " ", ACC)] if e.get("tag") else []
    line(y + STEP * 0.26, tag + [(e["name"], TXT)], True, SIZE, 1150)
    line(y + STEP * 0.71, [(e["detail"], MUT)], False, SIZE, 1120)
    y += STEP
img.save(out)
