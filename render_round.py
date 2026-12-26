"""Render one day's workout for a round watch face (Garmin fenix 9 Pro 47mm, 454x454).

Usage: python3 -I render_round.py day.json workout-day.png

Output is 1816 px wide (4x the watch's pixels). The text is the same size every day
(44 px on the watch, set by the Fri Dec 25 Core card), two lines per exercise. A
four-exercise day fits one screen; longer days make a taller card that scrolls. The top
and bottom are kept inside the round screen's curve.

day.json:
{
  "title": "THU LEGS",
  "note": "Deload: cut ~15%",                     # optional small line under the title
  "exercises": [{"tag": "A1", "name": "Belt Squat", "detail": "3×8 · 165"}]
}
"tag" is optional.

Add "split": true to put at most 4 exercises on each card, so every card is square and
fills the whole watch screen at the full text size. With more than 4 exercises the files
are named like workout-day-1.png and workout-day-2.png; superset pairs stay together.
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
F = 44 * 4  # exercise text size, fixed so every day matches
cache = {}


def font(bold, px):
    key = (bold, int(px))
    if key not in cache:
        try:
            f = ImageFont.truetype(ROBOTO, int(px))
            want = {b"Width": 100, b"Weight": 700 if bold else 500}
            f.set_variation_by_axes([want[a["name"]] for a in f.get_variation_axes()])
        except (OSError, KeyError):
            f = ImageFont.truetype(D + ("-Bold.ttf" if bold else ".ttf"), int(px))
        cache[key] = f
    return cache[key]


g = ImageDraw.Draw(Image.new("RGB", (8, 8)))  # for measuring; replaced below
ex = day.get("exercises", [])
CAP, DESC = 0.73, 0.20  # cap height and descender as a share of the font size


def rows(ex):
    """Each row: (parts, relative size, gap above in font sizes)."""
    dow, _, session = day["title"].partition(" ")
    r = [([(dow + " ", ACC, True), (session, TXT, True)], 1.15, 0)]
    if day.get("note"):
        r.append(([(day["note"], ACC, False)], 0.7, 0.3))
    if not ex:
        r.append(([("Rest day", TXT, True)], 1.3, 0.6))
    prev = None
    for i, e in enumerate(ex):
        tag = e.get("tag", "")
        gap = 0.7 if i and tag[:1] != prev else 0.42  # extra space between superset pairs
        prev = tag[:1]
        name = ([(tag + " ", ACC, True)] if tag else []) + [(e["name"], TXT, True)]
        r.append((name, 1, gap))
        r.append(([(e["detail"], MUT, True)], 1, 0.22))
    return r


def row_width(parts, size):
    return sum(g.textlength(t, font=font(b, size)) for t, _, b in parts)


def shrink(parts, s):
    """Only a line wider than the whole screen gets smaller."""
    size = s
    while row_width(parts, size * F) > 2 * R * 0.97:
        size *= 0.98
    if size < s:
        print("TOO LONG, shrunk:", "".join(t for t, _, _ in parts))
    return size


def place(rs, H, squeeze=1.0):
    """Baselines if every row fits a card of height H with rounded ends, else None."""
    height = sum((CAP * s + (gap * squeeze if i else 0)) * F for i, (_, s, gap) in enumerate(rs))
    free = H - 2 * (S / 2 - R) - height
    if free < 0:
        return None
    for step in sorted(range(41), key=lambda k: abs(k - 20)):  # as centred as possible
        y, bases = S / 2 - R + free * step / 40, []
        for i, (parts, s, gap) in enumerate(rs):
            y += gap * squeeze * F if i else 0
            bottom = y + CAP * s * F
            far = max(S / 2 - y, bottom + DESC * 0.5 * s * F - (H - S / 2), 0)
            w = row_width(parts, s * F)
            if far >= R or w / 2 > math.sqrt(R * R - far * far):
                break
            bases.append((bottom, w))
            y = bottom
        else:
            return bases
    return None


def draw(ex, path, split=False):
    rs = [(p, shrink(p, s), gap) for p, s, gap in rows(ex)]
    H, bases = S, None
    for k in range(20, 13, -1):  # tighten the gaps a little before growing past one screen
        bases = place(rs, S, k / 20)
        if bases:
            break
    if split and not bases:  # exercise text stays full size; only the title gives way
        for t, k in [(t, k) for t in range(22, 14, -1) for k in range(20, 9, -1)]:
            trial = [(rs[0][0], t / 20, 0)] + rs[1:]
            bases = place(trial, S, k / 20)
            if bases:
                rs = trial
                break
    while not bases:
        H += 8
        bases = place(rs, H)
    img = Image.new("RGB", (S, H), BG)
    pen = ImageDraw.Draw(img)
    for (parts, s, _), (base, w) in zip(rs, bases):
        x = (S - w) / 2
        for t, c, b in parts:
            pen.text((x, base), t, font=font(b, s * F), fill=c, anchor="ls")
            x += g.textlength(t, font=font(b, s * F))
    img.save(path)
    print(f"{path}: {len(ex)} exercises, {S}x{H}, {H / S:.2f} screens tall, "
          f"text {F / 4:.0f} px on the watch")


if day.get("split") and len(ex) > 4:
    cards = [ex[i:i + 4] for i in range(0, len(ex), 4)]
    stem, ext = out.rsplit(".", 1)
    for n, chunk in enumerate(cards, 1):
        draw(chunk, f"{stem}-{n}.{ext}", split=True)
else:
    draw(ex, out)
