"""Render one day's workout for a notification picture on a Garmin fenix 9 Pro 47mm.

Usage: python3 -I render_watch.py day.json workout-day.png

The watch shrinks any notification picture to fit a square box about 285 px wide in the
middle of its 454 px screen (measured from photos, Dec 25 2026), so a taller picture only
makes the text smaller. This card is therefore always square, runs edge to edge, and has
no title, because the notification label above it already gives the day and session.
Exercise text is the same size every day (that of the Fri Dec 25 Core card).

day.json:
{
  "title": "SAT UPPER",                           # for reference, not drawn
  "note": "Deload: cut ~15%",                     # optional small line at the top
  "exercises": [{"tag": "A2", "name": "1-Arm Row", "sets": "3×8", "weight": "115"}]
}
"tag" and "weight" are optional. Up to 4 exercises get two lines each; 5-9 get one line
each. A row that is too wide is reported as TOO LONG: shorten its name and run again.
"""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

day = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2] if len(sys.argv) > 2 else "workout-day.png"
S, F, M = 1816, 176, 14  # card size, exercise text size, side margin
BG, TXT, MUT, ACC = (0, 0, 0), (236, 238, 241), (176, 182, 192), (232, 120, 60)
ROBOTO = "/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf"
FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
CAP = 0.73


def font(size):
    try:
        f = ImageFont.truetype(ROBOTO, int(size))
        want = {b"Width": 75, b"Weight": 700}
        f.set_variation_by_axes([want[a["name"]] for a in f.get_variation_axes()])
        return f
    except (OSError, KeyError):
        return ImageFont.truetype(FALLBACK, int(size))


img = Image.new("RGB", (S, S), BG)
g = ImageDraw.Draw(img)


def width(parts, f):
    return sum(g.textlength(t, font=f) for t, _ in parts)


def text(x, base, parts, f):
    for t, c in parts:
        g.text((x, base), t, font=f, fill=c, anchor="ls")
        x += g.textlength(t, font=f)


ex = day.get("exercises", [])
two = len(ex) <= 4
rows = []  # (left parts, right parts or None for centred, size, gap above)
if day.get("note"):
    rows.append(([(day["note"], ACC)], None, F * 0.75, 0))
if not ex:
    rows.append(([("Rest day", TXT)], None, F * 1.3, 0))
prev = None
for i, e in enumerate(ex):
    tag, group = e.get("tag", ""), e.get("tag", "")[:1]
    name = ([(tag + " ", ACC)] if tag else []) + [(e["name"], TXT)]
    info = [(e["sets"], MUT)] + ([("  " + e["weight"], TXT)] if e.get("weight") else [])
    gap = 1.7 if i and group != prev else 1.0
    prev = group
    if two:
        rows.append((name, None, F, 2.0))
        rows.append((info, None, F, 0.9))
    else:
        rows.append((name, info, F, gap))

base_font = font(F)
weight_w = max([g.textlength(e["weight"], font=base_font) for e in ex if e.get("weight")] or [0])
sets_edge = S - M - (weight_w + F * 0.42 if weight_w else 0)  # right edge of the sets column
used = sum(CAP * r[2] for r in rows)
units = sum(r[3] for r in rows[1:])
pad = F * 0.22  # top and bottom, leaves room for descenders
unit = min((S - 2 * pad - used) / units, F * 0.75) if units else 0
y = (S - used - unit * units) / 2
for i, (left, right, size, gap) in enumerate(rows):
    y += (gap * unit if i else 0) + CAP * size
    f = font(size)
    need = width(left, f)
    if right:
        need += g.textlength(right[0][0], font=f) + F * 0.3 + (S - M - sets_edge)
    if need > S - 2 * M:
        print(f"TOO LONG by {need / (S - 2 * M) - 1:.0%}:", "".join(t for t, _ in left))
    if right is None:
        text((S - width(left, f)) / 2, y, left, f)
    else:
        text(M, y, left, f)
        g.text((sets_edge, y), right[0][0], font=f, fill=right[0][1], anchor="rs")
        if len(right) > 1:
            g.text((S - M, y), right[1][0].strip(), font=f, fill=right[1][1], anchor="rs")
img.save(out)
print(f"{len(ex)} exercises, {'two lines' if two else 'one line'} each, {S}x{S}")
