"""Render the weekly workout schedule for the Samsung Frame (3840x2160 PNG).

Usage: python3 -I render.py week.json workout-week.png

week.json:
{
  "title": "THIS WEEK'S TRAINING",
  "subtitle": "8-Week Plan · Phase 2 · Week 5   |   Dec 20 – 26",
  "note_right": "Compounds 8 reps · Accessories 10–12 · ~2 RIR",
  "accent_right": "Hip-friendly swaps active",          # optional, "" to hide
  "days": [                                             # exactly 7, Sun..Sat
    {"dow": "SUN", "date": "Dec 20", "name": "Lower", "format": "Straight sets",
     "exercises": [{"tag": "A1", "name": "Belt Squat", "detail": "3 × 8  ·  145 lb"}]}
  ]
}
"tag" is optional (superset label such as A1/A2; omit for straight sets and circuits).
"""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

week = json.load(open(sys.argv[1]))
out = sys.argv[2] if len(sys.argv) > 2 else "workout-week.png"

W, H = 3840, 2160
BG, CARD, TODAY = (18, 20, 24), (30, 33, 39), (42, 46, 54)
TXT, MUT, ACC, RULE = (236, 238, 241), (150, 156, 166), (232, 120, 60), (60, 64, 72)
img = Image.new("RGB", (W, H), BG)
g = ImageDraw.Draw(img)

FONT_DIRS = ["/usr/share/fonts/opentype/inter/", "/usr/share/fonts/truetype/inter/"]


def font(name, size):
    for d in FONT_DIRS:
        try:
            return ImageFont.truetype(d + name, size)
        except OSError:
            pass
    fallback = "DejaVuSans-Bold.ttf" if "Bold" in name or "Semi" in name else "DejaVuSans.ttf"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + fallback, size)


title = font("Inter-Bold.otf", 96)
sub = font("Inter-Medium.otf", 48)
dayf = font("Inter-Bold.otf", 64)
datef = font("Inter-Medium.otf", 40)
namef = font("Inter-Bold.otf", 56)
exf = font("Inter-SemiBold.otf", 36)
detf = font("Inter-Medium.otf", 32)
tagf = font("Inter-Bold.otf", 30)

g.text((120, 90), week.get("title", "THIS WEEK'S TRAINING"), font=title, fill=TXT)
g.text((120, 210), week.get("subtitle", ""), font=sub, fill=MUT)
g.text((W - 120, 120), week.get("note_right", ""), font=sub, fill=MUT, anchor="ra")
if week.get("accent_right"):
    g.text((W - 120, 190), week["accent_right"], font=sub, fill=ACC, anchor="ra")

x0, y0, gap = 120, 330, 32
cw = (W - 2 * x0 - 6 * gap) // 7
ch = H - y0 - 110


def wrap(text, f, width):
    lines, line = [], ""
    for word in text.split():
        test = (line + " " + word).strip()
        if g.textlength(test, font=f) <= width:
            line = test
        else:
            lines.append(line)
            line = word
    lines.append(line)
    return lines


for i, d in enumerate(week["days"][:7]):
    x = x0 + i * (cw + gap)
    g.rounded_rectangle((x, y0, x + cw, y0 + ch), radius=28, fill=TODAY if i == 0 else CARD)
    g.rectangle((x + 28, y0, x + cw - 28, y0 + 8), fill=ACC)
    px, y = x + 40, y0 + 50
    g.text((px, y), d["dow"], font=dayf, fill=ACC)
    g.text((x + cw - 40, y + 18), d["date"], font=datef, fill=MUT, anchor="ra")
    y += 100
    g.text((px, y), d["name"], font=namef, fill=TXT)
    y += 78
    g.text((px, y), d.get("format", ""), font=detf, fill=MUT)
    y += 66
    g.line((px, y, x + cw - 40, y), fill=RULE, width=2)
    y += 34
    for e in d.get("exercises", []):
        tag = e.get("tag")
        nx = px + (70 if tag else 0)
        if tag:
            g.text((px, y + 3), tag, font=tagf, fill=ACC)
        for ln in wrap(e["name"], exf, x + cw - 40 - nx):
            g.text((nx, y), ln, font=exf, fill=TXT)
            y += 46
        g.text((nx, y), e.get("detail", ""), font=detf, fill=MUT)
        y += 64

g.text((W // 2, H - 55), "From Gravl · updated weekly", font=datef, fill=(100, 106, 116), anchor="mm")
img.save(out)
print(out, img.size)
