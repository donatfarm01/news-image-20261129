#!/usr/bin/env python3
"""news-image-20261129: draw one newspaper-style image summing up the
world news of Sunday 29 November 2026.

Deterministic: fixed layout, fixed fonts, no randomness, no network, no
timestamps. Two runs write byte-identical PNGs.

Run:  python3 main.py [--out DIR]   (default out dir: /output)
Requires Pillow (PIL) and DejaVu fonts, both present on the build box.
"""

import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
MUTED = (90, 86, 76)
NAVY = (27, 58, 92)
RED = (176, 42, 48)
TEAL = (15, 107, 92)
OCHRE = (178, 116, 28)
PURPLE = (91, 74, 138)
GREEN = (46, 107, 52)
RULE = (26, 26, 26)
CARD = (255, 252, 244)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, max_w, lines, fnt, fill=INK, leading=1.28):
    """Draw lines, return y after last line."""
    lh = int(fnt.size * leading)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def hline(draw, x0, x1, y, fill=RULE, width=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---- small pictograms (drawn with primitives, 64x64 box) ----
def icon_ballot(draw, x, y, color):
    draw.rectangle([x + 8, y + 22, x + 56, y + 56], outline=color, width=4)
    draw.line([(x + 8, y + 22), (x + 56, y + 22)], fill=color, width=4)
    draw.rectangle([x + 22, y + 28, x + 42, y + 34], fill=color)
    draw.polygon([(x + 24, y + 20), (x + 32, y + 4), (x + 44, y + 8),
                  (x + 36, y + 20)], fill=color)


def icon_vote(draw, x, y, color):
    draw.rectangle([x + 8, y + 8, x + 56, y + 56], outline=color, width=4)
    draw.line([(x + 16, y + 34), (x + 28, y + 46), (x + 50, y + 18)],
              fill=color, width=6)


def icon_quake(draw, x, y, color):
    pts = [(x + 6, y + 32), (x + 16, y + 32), (x + 22, y + 14),
           (x + 30, y + 50), (x + 38, y + 20), (x + 44, y + 44),
           (x + 50, y + 32), (x + 58, y + 32)]
    draw.line(pts, fill=color, width=5, joint="curve")


def icon_rotate(draw, x, y, color):
    draw.arc([x + 10, y + 12, x + 54, y + 52], start=50, end=320,
             fill=color, width=5)
    draw.polygon([(x + 44, y + 6), (x + 58, y + 16), (x + 42, y + 24)],
                 fill=color)


def icon_tie(draw, x, y, color):
    draw.line([(x + 32, y + 8), (x + 32, y + 52)], fill=color, width=4)
    draw.line([(x + 12, y + 16), (x + 52, y + 16)], fill=color, width=4)
    draw.polygon([(x + 6, y + 22), (x + 20, y + 22), (x + 13, y + 40)],
                 outline=color, width=3)
    draw.polygon([(x + 44, y + 22), (x + 58, y + 22), (x + 51, y + 40)],
                 outline=color, width=3)


def icon_ball(draw, x, y, color):
    draw.ellipse([x + 10, y + 10, x + 54, y + 54], outline=color, width=4)
    draw.arc([x + 16, y + 2, x + 48, y + 62], start=300, end=60,
             fill=color, width=4)
    draw.arc([x + 16, y + 2, x + 48, y + 62], start=120, end=240,
             fill=color, width=4)


ICONS = {
    "ballot": icon_ballot,
    "vote": icon_vote,
    "quake": icon_quake,
    "rotate": icon_rotate,
    "tie": icon_tie,
    "ball": icon_ball,
}


def story_card(draw, x, y, w, h, kicker, kcolor, headline, body, icon):
    """One story block. Returns nothing; text is wrapped to fit."""
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10,
                           fill=CARD, outline=(205, 198, 180), width=1)
    pad = 16
    ix, iy = x + w - 76, y + 12
    ICONS[icon](draw, ix, iy, kcolor)
    kf = font(SANS_BOLD, 17)
    draw.text((x + pad, y + 14), kicker, font=kf, fill=kcolor)
    hf = font(SERIF, 27)
    lines = wrap(draw, headline, hf, w - pad * 2 - 78)
    yy = draw_text_block(draw, x + pad, y + 40, w - pad * 2 - 78,
                         lines, hf, leading=1.15)
    bf = font(SANS, 19)
    blines = wrap(draw, body, bf, w - pad * 2)
    draw_text_block(draw, x + pad, yy + 6, w - pad * 2, blines, bf,
                    fill=(58, 56, 50), leading=1.3)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------- masthead ----------
    title_f = font(SERIF, 56)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=title_f)
    d.text(((W - tw) / 2, 26), title, font=title_f, fill=NAVY)
    date_f = font(SANS_BOLD, 30)
    date = "SUNDAY  ·  29 NOVEMBER 2026"
    dw = d.textlength(date, font=date_f)
    d.text(((W - dw) / 2, 100), date, font=date_f, fill=RED)
    hline(d, 40, W - 40, 146, width=3)
    hline(d, 40, W - 40, 152, width=1)

    # ---------- lead: Spain votes today ----------
    lx, ly, lw, lh = 40, 168, W - 80, 158
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=10,
                        fill=(255, 250, 235), outline=(205, 198, 180), width=1)
    icon_ballot(d, lx + lw - 92, ly + 18, RED)
    kf = font(SANS_BOLD, 18)
    d.text((lx + 18, ly + 14), "SPAIN  ·  ELECTION DAY", font=kf, fill=RED)
    hf = font(SERIF, 33)
    d.text((lx + 18, ly + 42), "Spain votes in a snap election", font=hf, fill=INK)
    bf = font(SANS, 21)
    lead = ("38.7 million voters choose 350 Congress seats; the People's "
            "Party leads the polls at ~31.5%, with Vox at ~18% — the far "
            "right could enter government for the first time since Franco.")
    lines = wrap(d, lead, bf, lw - 130)
    draw_text_block(d, lx + 18, ly + 86, lw - 130, lines, bf,
                    fill=(58, 56, 50), leading=1.3)

    # ---------- 2 x 2 grid ----------
    gy, gh, gap = 342, 196, 16
    cw = (W - 80 - gap) // 2
    story_card(d, 40, gy, cw, gh,
               "TAIWAN  ·  LOCAL ELECTIONS", NAVY,
               "KMT holds Taipei; voters back nuclear",
               "Opposition wins 11 of 22 mayor and county posts to the "
               "DPP's 10. The nuclear referendum passes with 62% voting yes.",
               "vote")
    story_card(d, 40 + cw + gap, gy, cw, gh,
               "CALIFORNIA  ·  EARTHQUAKE", OCHRE,
               "Magnitude 5.0 quake rattles Los Angeles",
               "Tremors felt across the LA area after a quake off the coast; "
               "smoke spotted at Chevron's El Segundo refinery.",
               "quake")
    story_card(d, 40, gy + gh + gap, cw, gh,
               "ISRAEL  ·  UNITY TALKS", PURPLE,
               "Netanyahu offers rival first turn as PM",
               "The PM proposes a unity government with ex-military chief "
               "Gadi Eisenkot serving first in rotation; talks open today.",
               "rotate")
    story_card(d, 40 + cw + gap, gy + gh + gap, cw, gh,
               "NEW ZEALAND  ·  ELECTION", TEAL,
               "Vote ends in deadlock; outsider is kingmaker",
               "The ruling coalition falls short of a majority and seeks "
               "support from a centrist party as talks begin.",
               "tie")

    # ---------- sport strip ----------
    sy = gy + 2 * gh + gap + 16
    sh = 108
    d.rounded_rectangle([40, sy, W - 40, sy + sh], radius=10,
                        fill=(238, 246, 238), outline=(205, 198, 180), width=1)
    icon_ball(d, W - 40 - 92, sy + 22, GREEN)
    kf = font(SANS_BOLD, 18)
    d.text((58, sy + 12), "SPORT  ·  DAVIS CUP", font=kf, fill=GREEN)
    hf = font(SERIF, 29)
    d.text((58, sy + 38), "Spain reach the Davis Cup final",
           font=hf, fill=INK)
    bf = font(SANS, 20)
    d.text((58, sy + 76),
           "Alcaraz powers a 2–0 win over Britain in Bologna.",
           font=bf, fill=(58, 56, 50))

    # ---------- footer briefs ----------
    fy = sy + sh + 18
    hline(d, 40, W - 40, fy, width=2)
    ff = font(SANS, 18)
    briefs = [
        "UK net migration falls to its lowest since 1997.",
        "Saudi Arabia intercepts Houthi missiles aimed at Riyadh.",
        "Chess: Gukesh–Sindarov draw Game 4; final level at 2–2.",
    ]
    yy = fy + 12
    for b in briefs:
        d.text((58, yy), "•  " + b, font=ff, fill=(58, 56, 50))
        yy += 26
    hline(d, 40, W - 40, yy + 8, width=1)
    sf = font(SANS, 15)
    foot = "All stories reported on Sunday 29 November 2026  ·  make.fun"
    fw = d.textlength(foot, font=sf)
    d.text(((W - fw) / 2, yy + 16), foot, font=sf, fill=MUTED)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/output")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    img = build()
    path = os.path.join(args.out, "entry.png")
    img.save(path, format="PNG", optimize=True)
    print("wrote", path, img.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
