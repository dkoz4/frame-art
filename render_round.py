"""Render one day's workout to fill a round watch face (Garmin fenix 9 Pro 47mm, 454x454).

Usage: python3 -I render_round.py day.json workout-day.png

Output is 1816x1816 (4x the watch's pixels). All text stays inside the circle and is
drawn at the largest size that fits, trying one line and two lines per exercise.

day.json:
{
  "title": "THU LEGS",
  "note": "Deload: cut ~15%",                     # optional small line under the title
  "exercises": [{"tag": "A1", "name": "Belt Squat", "detail": "3×8 · 165"}]
}
"tag" is optional.
"""
import json
import math
import sys

from PIL import Image, ImageDraw, ImageFont

day = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2] if len(sys.argv) > 2 else "workout-day.png"
S = 454 * 4
R = S / 2 * 0.975  # small safety margin inside the bezel
BG, TXT, MUT, ACC = (0, 0, 0), (236, 238, 241), (176, 182, 192), (232, 120, 60)
ROBOTO = "/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf"
D = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed"  # fallback
cache = {}


def font(bold, px):
    key = (bold, int(px))
    if key not in cache:
        try:
            f = ImageFont.truetype(ROBOTO, int(px))
            want = {b"Width": 75, b"Weight": 700 if bold else 500}
            f.set_variation_by_axes([want[a["name"]] for a in f.get_variation_axes()])
        except (OSError, KeyError):
            f = ImageFont.truetype(D + ("-Bold.ttf" if bold else ".ttf"), int(px))
        cache[key] = f
    return cache[key]


img = Image.new("RGB", (S, S), BG)
g = ImageDraw.Draw(img)
ex = day.get("exercises", [])
CAP, DESC = 0.73, 0.20  # cap height and descender as a share of the font size


def rows(two_line):
    """Each row: (parts, relative size, gap above in font sizes)."""
    dow, _, session = day["title"].partition(" ")
    r = [([(dow + " ", ACC, True), (session, TXT, True)], 1.15, 0)]
    if day.get("note"):
        r.append(([(day["note"], ACC, False)], 0.7, 0.2))
    if not ex:
        r.append(([("Rest day", TXT, True)], 1.3, 0.6))
    prev = None
    for e in ex:
        tag = e.get("tag", "")
        group = tag[:1] if tag else None
        gap = 0.42 if (group != prev or two_line) else 0.28
        prev = group
        name = ([(tag + " ", ACC, True)] if tag else []) + [(e["name"], TXT, True)]
        if two_line:
            r.append((name, 1, gap))
            r.append(([(e["detail"], MUT, True)], 1, 0.22))
        else:
            r.append((name + [("  " + e["detail"], MUT, True)], 1, gap))
    return r


def place(rs, f, spread=1.0):
    """Baselines for font size f if every row fits inside the circle, else None."""
    height = sum((CAP * s + (gap * spread if i else 0)) * f for i, (_, s, gap) in enumerate(rs))
    free = 2 * R - height
    if free < 0:
        return None
    widths = [sum(g.textlength(t, font=font(b, s * f)) for t, _, b in p) for p, s, _ in rs]
    for step in sorted(range(41), key=lambda k: abs(k - 20)):  # as centred as possible
        top = S / 2 - R + free * step / 40
        y, bases, ok = top, [], True
        for i, ((_, s, gap), w) in enumerate(zip(rs, widths)):
            y += gap * spread * f if i else 0
            bottom = y + CAP * s * f
            far = max(abs(y - S / 2), abs(bottom + DESC * 0.5 * s * f - S / 2))
            if far >= R or w / 2 > math.sqrt(R * R - far * far):
                ok = False
                break
            bases.append((bottom, w))
            y = bottom
        if ok:
            return bases
    return None


best = None
for two in (False, True):
    rs = rows(two)
    lo, hi = 20, 400
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if place(rs, mid) else (lo, mid)
    if best is None or lo > best[0]:
        best = (lo, rs, two)
f, rs, two = best
if not two:
    f = int(f * 0.96)  # give up a hair of size for better spacing
spread = max(k / 20 for k in range(20, 61) if place(rs, f, k / 20))  # use spare height
for (parts, s, _), (base, w) in zip(rs, place(rs, f, spread)):
    x = (S - w) / 2
    for t, c, b in parts:
        g.text((x, base), t, font=font(b, s * f), fill=c, anchor="ls")
        x += g.textlength(t, font=font(b, s * f))
img.save(out)
print(f"{len(ex)} exercises, {'two lines' if two else 'one line'} each, "
      f"text {f / 4:.0f} px on the watch")
