"""Render one day's workout as a watch-friendly card (PNG, 1800 px wide).

Usage: python3 -I render_day.py day.json workout-day.png

day.json:
{
  "title": "THU LEGS",
  "subtitle": "Dec 24  ·  Supersets",
  "exercises": [{"tag": "A1", "name": "Belt Squat", "detail": "3 × 8  ·  165 lb"}]
}
"scale" (optional, default 1) enlarges all text, e.g. 1.25.
"tag" is optional. Fits 1-10 exercises; an empty list draws a rest-day card.
Text size is fixed and the card grows taller with more exercises; a name
too wide for the card is shrunk by up to 10%, or else wrapped onto a second line.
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
Z = float(day.get("scale", 1))
TOP, STEP, SIZE = 312 * Z, 218 * Z, 92 * Z  # header height, height per exercise, text size
MAX_W = 1170
ex = day.get("exercises", [])
g = ImageDraw.Draw(Image.new("RGB", (8, 8)))  # for measuring; replaced below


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


def width(text, size):
    return g.textlength(text, font=font(True, size)) / K


def wrap(e):
    """Name lines (tag included on the first); two or more only if a small shrink won't fit it."""
    full = (e["tag"] + " " if e.get("tag") else "") + e["name"]
    if width(full, SIZE * 0.9) <= MAX_W:
        return [full]
    lines = [""]
    for word in full.split():
        test = (lines[-1] + " " + word).strip()
        if lines[-1] and width(test, SIZE) > MAX_W:
            lines.append(word)
        else:
            lines[-1] = test
    return lines


names = [wrap(e) for e in ex]
EXTRA = STEP * 0.45  # height of each additional name line
body = STEP * len(ex) + EXTRA * sum(len(n) - 1 for n in names)
H = max(S, TOP + body + 20)
img = Image.new("RGB", (int(S * K), int(H * K)), BG)
g = ImageDraw.Draw(img)

dow, _, session = day["title"].partition(" ")
line(120 * Z, [(dow + " ", ACC), (session, TXT)], True, 146 * Z, 1130)
line(245 * Z, [(day.get("subtitle", ""), MUT)], False, 76 * Z, 1130)
if not ex:
    line(620, [("Rest day", TXT)], True, 110, 900)
y = TOP + (H - 20 - TOP - body) / 2
for e, lines in zip(ex, names):
    for i, text in enumerate(lines):
        parts = [(text, TXT)]
        if i == 0 and e.get("tag"):
            parts = [(e["tag"], ACC), (text[len(e["tag"]):], TXT)]
        line(y + STEP * 0.26, parts, True, SIZE, MAX_W)
        if i < len(lines) - 1:
            y += EXTRA
    line(y + STEP * 0.71, [(e["detail"], MUT)], False, SIZE, 1150)
    y += STEP
img.save(out)
