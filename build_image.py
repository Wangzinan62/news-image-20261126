#!/usr/bin/env python3
"""Draw 'The World in One Picture' — broadsheet front page, 26 November 2026.

Pure PIL drawing: beige paper, ink text, red kickers, navy accents.
No AI image generation, no external assets beyond the Noto fonts.
Run:  python3 build_image.py   -> writes entry.png next to this file.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

PAPER = (246, 241, 229)   # #f6f1e5
INK = (22, 24, 29)        # #16181d
RED = (179, 49, 42)       # #b3312a
NAVY = (36, 66, 92)       # #24425c
HAIR = (154, 147, 138)    # hairline grey
WHITE = (246, 241, 229)

FONT_DIR = "/usr/share/fonts/truetype/noto"
SERIF_BLACK = os.path.join(FONT_DIR, "NotoSerif-Black.ttf")
SANS_BLACK = os.path.join(FONT_DIR, "NotoSans-Black.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")

W, H = 1024, 1024
MARGIN = 36
CW = W - 2 * MARGIN  # 952 usable width


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns list of lines that fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    """Draw stacked lines; returns y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_block(draw, text, path, start_size, max_width, max_lines, min_size=18):
    """Shrink font until the wrapped text fits within max_lines lines."""
    size = start_size
    while size > min_size:
        fnt = font(path, size)
        lines = wrap(draw, text, fnt, max_width)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= 2
    fnt = font(path, min_size)
    lines = wrap(draw, text, fnt, max_width)
    if len(lines) > max_lines:
        raise ValueError("cannot fit %r in %d lines at %dpx"
                         % (text[:40], max_lines, min_size))
    return fnt, lines


def letterspaced(draw, text, cx, y, fnt, fill, tracking=6):
    """Draw centred text with extra tracking between letters."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


def rule(draw, x0, x1, y, fill=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- icons
def icon_war(d, x, y, s=46):
    # red starburst
    import math
    cx, cy = x + s / 2, y + s / 2
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        r = s / 2 if i % 2 == 0 else s / 5
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=RED)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=PAPER)


def icon_markets(d, x, y, s=46):
    # rising chart arrow
    pts = [(x + 2, y + s - 10), (x + s * 0.35, y + s * 0.55),
           (x + s * 0.55, y + s * 0.7), (x + s - 8, y + 6)]
    d.line(pts, fill=NAVY, width=5, joint="curve")
    d.polygon([(x + s - 8, y + 2), (x + s - 8, y + 16), (x + s + 2, y + 6)],
              fill=RED)
    d.line([(x + 2, y + s - 2), (x + s - 2, y + s - 2)], fill=HAIR, width=2)


def icon_tech(d, x, y, s=46):
    # satellite: body + two solar panels
    d.rectangle([x + 16, y + 16, x + 30, y + 30], fill=NAVY)
    d.rectangle([x + 2, y + 19, x + 14, y + 27], fill=RED)
    d.rectangle([x + 32, y + 19, x + 44, y + 27], fill=RED)
    d.line([(x + 23, y + 16), (x + 30, y + 6)], fill=INK, width=3)
    d.ellipse([x + 28, y + 4, x + 34, y + 10], fill=RED)


def icon_disaster(d, x, y, s=46):
    # flame
    d.polygon([(x + 23, y + 2), (x + 34, y + 18), (x + 40, y + 30),
               (x + 34, y + 42), (x + 12, y + 42), (x + 6, y + 30),
               (x + 12, y + 18)], fill=RED)
    d.polygon([(x + 23, y + 20), (x + 29, y + 28), (x + 28, y + 38),
               (x + 18, y + 38), (x + 17, y + 28)], fill=PAPER)


def icon_sport(d, x, y, s=46):
    # american football
    d.ellipse([x + 2, y + 12, x + 44, y + 34], fill=NAVY)
    d.line([(x + 15, y + 23), (x + 31, y + 23)], fill=WHITE, width=3)
    for lx in (18, 23, 28):
        d.line([(lx, y + 19), (lx, y + 27)], fill=WHITE, width=2)


def draw_ship(d, x, y, w, h):
    """Simple cargo ship with stacked containers + waves."""
    # containers
    d.rectangle([x + 18, y + 8, x + 78, y + 34], fill=RED)
    d.rectangle([x + 84, y + 8, x + 144, y + 34], fill=NAVY)
    d.rectangle([x + 48, y + 38, x + 108, y + 62], fill=INK)
    d.rectangle([x + 114, y + 38, x + 164, y + 62], fill=RED)
    # bridge tower
    d.rectangle([x + 172, y + 14, x + 196, y + 62], fill=NAVY)
    d.rectangle([x + 176, y + 20, x + 192, y + 28], fill=PAPER)
    d.rectangle([x + 176, y + 32, x + 192, y + 40], fill=PAPER)
    # hull
    d.polygon([(x, y + 64), (x + w, y + 64), (x + w - 26, y + 96),
               (x + 22, y + 96)], fill=NAVY)
    d.rectangle([x + 6, y + 70, x + w - 6, y + 76], fill=RED)
    # waves
    for i, wx in enumerate(range(x, x + w - 30, 46)):
        d.arc([wx, y + h - 14, wx + 34, y + h + 4], 180, 360, fill=NAVY, width=3)


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # double border frame
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=3)
    d.rectangle([22, 22, W - 23, H - 23], outline=HAIR, width=1)

    y = 26
    # 1. masthead
    f_mast = font(SANS_BOLD, 25)
    letterspaced(d, "THE WORLD IN ONE PICTURE", W // 2, y, f_mast, INK, tracking=7)
    y = 26 + 30
    rule(d, MARGIN, W - MARGIN, y, fill=HAIR, width=1)
    y += 8

    # 2. date, two lines
    f_day = font(SERIF_BLACK, 76)
    d.text((W // 2, y), "THURSDAY", font=f_day, fill=INK, anchor="ma")
    y += 84
    f_date = font(SERIF_BLACK, 48)
    d.text((W // 2, y), "26 NOVEMBER 2026", font=f_date, fill=INK, anchor="ma")
    y += 56
    rule(d, MARGIN, W - MARGIN, y, fill=INK, width=3)
    y += 12

    # 3. lead story
    f_kick = font(SANS_BLACK, 24)
    d.text((MARGIN, y), "TRADE", font=f_kick, fill=RED)
    y += 32
    headline = "AMERICA PROPOSES NEW TARIFFS ON 14 NATIONS"
    f_head, head_lines = fit_block(d, headline, SERIF_BLACK, 56, CW, 2)
    y = draw_lines(d, head_lines, MARGIN, y, f_head, INK, 58)
    y += 6

    deck = ("Washington's trade chief proposes duties of up to 20% on "
            "Chinese goods \u2014 and more on allies from the EU to Japan. "
            "Beijing and Brussels reject the case.")
    f_deck, deck_lines = fit_block(d, deck, SANS_BOLD, 22, 600, 3, min_size=20)
    ill_x, ill_w = W - MARGIN - 300, 300
    ill_y = y
    deck_bottom = draw_lines(d, deck_lines, MARGIN, y, f_deck, INK, 26)
    draw_ship(d, ill_x, ill_y - 4, ill_w, 84)
    y = max(deck_bottom, ill_y + 84) + 8
    rule(d, MARGIN, W - MARGIN, y, fill=INK, width=2)
    y += 12

    # 4. five smaller blocks: row of 3, row of 2
    blocks = [
        ("WAR", "IRAN STRIKES U.S. TARGETS IN BAHRAIN",
         "A two-month lull ends as Tehran hits American targets a third "
         "time; Washington answers back.", icon_war),
        ("MARKETS", "DOW TOPS 50,000 FOR THE FIRST TIME",
         "Hot GDP and inflation data put a December Fed rate rise near "
         "certain.", icon_markets),
        ("TECH", "FCC CLEARS SPACEX'S ORBITAL AI DATA CENTERS",
         "Up to a million satellites approved for a computing network in "
         "low orbit.", icon_tech),
        ("DISASTER", "CAIRO TANKER FIRE KILLS AT LEAST 31",
         "A fuel truck crash sparks a highway blaze in Giza; dozens more "
         "are hurt.", icon_disaster),
        ("SPORT", "THANKSGIVING THRILLERS: BEARS, EAGLES, BILLS WIN",
         "All three NFL holiday games are decided in the final seconds.",
         icon_sport),
    ]
    gap = 20
    col_w3 = (CW - 2 * gap) // 3
    col_w2 = (CW - gap) // 2
    row1_y = y
    bottoms = []
    for i, (kick, head, dk, icon) in enumerate(blocks[:3]):
        bx = MARGIN + i * (col_w3 + gap)
        icon(d, bx + col_w3 - 46, row1_y, 46)
        bottoms.append(draw_small_block(d, bx, row1_y, col_w3 - 52,
                                         kick, head, dk))
    row1_bottom = max(bottoms)
    for i in range(2):
        bx = MARGIN + i * (col_w3 + gap)
        d.line([(bx + col_w3 + gap // 2, row1_y),
                (bx + col_w3 + gap // 2, row1_bottom - 6)],
               fill=HAIR, width=1)
    y = row1_bottom + 8
    rule(d, MARGIN, W - MARGIN, y, fill=HAIR, width=1)
    y += 10
    row2_y = y
    bottoms = []
    for i, (kick, head, dk, icon) in enumerate(blocks[3:]):
        bx = MARGIN + i * (col_w2 + gap)
        icon(d, bx + col_w2 - 46, row2_y, 46)
        bottoms.append(draw_small_block(d, bx, row2_y, col_w2 - 52,
                                         kick, head, dk))
    row2_bottom = max(bottoms)
    bx = MARGIN
    d.line([(bx + col_w2 + gap // 2, row2_y),
            (bx + col_w2 + gap // 2, row2_bottom - 6)],
           fill=HAIR, width=1)
    y = row2_bottom

    # 5. bottom dark ticker band, placed just below the last row
    band_h = 64
    band_y = y + 8
    d.rectangle([MARGIN, band_y, W - MARGIN, band_y + band_h], fill=NAVY)
    ticker = ("ALSO TODAY \u00b7 Macy's parade postponed to Saturday by "
              "storms \u2014 a first \u00b7 Kim orders nuclear arsenal "
              "expansion \u00b7 Shenzhou-24 carries Pakistan's first "
              "astronaut to Tiangong")
    f_tick, tick_lines = fit_block(d, ticker, SANS_BOLD, 20, CW - 28, 2,
                                   min_size=17)
    ty = band_y + (band_h - len(tick_lines) * 24) // 2
    for line in tick_lines:
        d.text((W // 2, ty), line, font=f_tick, fill=WHITE, anchor="ma")
        ty += 24

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes",
          "ticker band bottom:", band_y + band_h)


def draw_small_block(d, x, y, width, kicker, headline, deck):
    f_kick = font(SANS_BLACK, 22)
    d.text((x, y), kicker, font=f_kick, fill=RED)
    y += 26
    f_head, head_lines = fit_block(d, headline, SANS_BLACK, 36, width, 4,
                                   min_size=34)
    y = draw_lines(d, head_lines, x, y, f_head, INK, 36)
    y += 4
    f_deck, deck_lines = fit_block(d, deck, SANS_BOLD, 18, width, 4,
                                   min_size=15)
    y = draw_lines(d, deck_lines, x, y, f_deck, INK, 19)
    return y


if __name__ == "__main__":
    build()
