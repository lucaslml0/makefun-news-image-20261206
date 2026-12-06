#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

Drawn entirely with Pillow: no downloaded pictures, no clock reads, no
randomness, so two runs produce byte-identical output.
Run:  python3 draw_entry.py   -> writes entry.png next to this file.
"""

import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

# --- colours: newsprint page ----------------------------------------------
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (28, 52, 92)
GOLD = (176, 132, 30)
TEAL = (24, 96, 88)
ORANGE = (214, 96, 24)
GREY = (96, 96, 92)
FAINT = (190, 184, 170)
PANEL = (232, 226, 208)
SKY = (214, 230, 240)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, fnt, max_w):
    """Greedy word wrap into lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def put_lines(draw, x, y, lines, fnt, fill=INK, gap=None):
    if gap is None:
        gap = int(fnt.size * 1.28)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += gap
    return y


# --- pictograms: plain shapes, no flags, no faces --------------------------

def pic_court(d, x, y, s):
    """Courthouse: pediment, columns, steps (the execution story)."""
    d.rectangle([x, y, x + s, y + s], fill=PANEL)
    # pediment triangle
    d.polygon([(x + int(s * 0.08), y + int(s * 0.30)),
               (x + s // 2, y + int(s * 0.08)),
               (x + int(s * 0.92), y + int(s * 0.30))], fill=NAVY)
    # entablature band
    d.rectangle([x + int(s * 0.08), y + int(s * 0.30),
                 x + int(s * 0.92), y + int(s * 0.38)], fill=NAVY)
    # four columns
    for i in range(4):
        cx = x + int(s * (0.16 + i * 0.22))
        d.rectangle([cx, y + int(s * 0.40), cx + int(s * 0.07),
                     y + int(s * 0.78)], fill=INK)
    # steps
    for i, wy in enumerate((0.80, 0.86, 0.92)):
        w = int(s * (0.88 - i * 0.06))
        d.rectangle([x + (s - w) // 2, y + int(s * wy),
                     x + (s - w) // 2 + w, y + int(s * wy) + int(s * 0.04)],
                    fill=INK)
    # small star in the pediment
    cx, cy = x + s // 2, y + int(s * 0.22)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GOLD)


def pic_tunnel(d, x, y, s):
    """Road tunnel with fire and smoke (China tunnel blaze)."""
    d.rectangle([x, y, x + s, y + s], fill=(58, 58, 66))
    # tunnel mouth: pale arch
    d.pieslice([x + int(s * 0.10), y + int(s * 0.18),
                x + int(s * 0.90), y + int(s * 0.98)], 180, 360,
               fill=(120, 122, 130))
    d.rectangle([x + int(s * 0.10), y + int(s * 0.58),
                 x + int(s * 0.90), y + int(s * 0.98)], fill=(120, 122, 130))
    # road
    d.rectangle([x + int(s * 0.34), y + int(s * 0.86),
                 x + int(s * 0.66), y + int(s * 0.98)], fill=(210, 210, 205))
    # flame in the mouth
    fx, fy = x + s // 2, y + int(s * 0.62)
    d.polygon([(fx - 18, fy + 24), (fx - 6, fy + 4), (fx, fy - 16),
               (fx + 8, fy + 6), (fx + 18, fy + 24)], fill=ORANGE)
    d.polygon([(fx - 9, fy + 24), (fx - 2, fy + 10), (fx + 3, fy + 24)],
              fill=GOLD)
    # smoke puffs rising
    for sx, sy, r in ((0.40, 0.30, 9), (0.55, 0.22, 11), (0.68, 0.32, 8)):
        d.ellipse([x + int(s * sx) - r, y + int(s * sy) - r,
                   x + int(s * sx) + r, y + int(s * sy) + r],
                  fill=(200, 200, 195))


def pic_rocket(d, x, y, s):
    """Rocket climbing with an exhaust flame (Houthi strike on Riyadh)."""
    d.rectangle([x, y, x + s, y + s], fill=PANEL)
    # motion lines
    for wy in (0.22, 0.40, 0.58):
        d.line([(x + int(s * 0.12), y + int(s * wy)),
                (x + int(s * 0.30), y + int(s * wy))], fill=GREY, width=3)
    # rocket body, tilted up-right
    cx, cy = x + int(s * 0.55), y + int(s * 0.48)
    d.polygon([(cx - 14, cy + 34), (cx - 14, cy - 6), (cx, cy - 34),
               (cx + 14, cy - 6), (cx + 14, cy + 34)], fill=INK)
    d.polygon([(cx - 14, cy - 6), (cx, cy - 34), (cx + 14, cy - 6)],
              fill=RED)
    d.polygon([(cx - 14, cy + 30), (cx - 30, cy + 48), (cx - 14, cy + 42)],
              fill=RED)
    d.polygon([(cx + 14, cy + 30), (cx + 30, cy + 48), (cx + 14, cy + 42)],
              fill=RED)
    # window
    d.ellipse([cx - 6, cy - 12, cx + 6, cy], fill=SKY)
    # exhaust flame
    d.polygon([(cx - 10, cy + 36), (cx, cy + 62), (cx + 10, cy + 36)],
              fill=ORANGE)
    d.polygon([(cx - 5, cy + 36), (cx, cy + 52), (cx + 5, cy + 36)],
              fill=GOLD)


def pic_podium(d, x, y, s):
    """Podium with a microphone (press secretary appointment)."""
    d.rectangle([x, y, x + s, y + s], fill=PANEL)
    # microphone: stand + head
    mx = x + int(s * 0.50)
    d.line([(mx, y + int(s * 0.30)), (mx, y + int(s * 0.58))],
           fill=INK, width=4)
    d.ellipse([mx - 11, y + int(s * 0.14), mx + 11, y + int(s * 0.32)],
              fill=INK)
    d.line([(mx - 8, y + int(s * 0.20)), (mx + 8, y + int(s * 0.20))],
           fill=PANEL, width=2)
    d.line([(mx - 8, y + int(s * 0.26)), (mx + 8, y + int(s * 0.26))],
           fill=PANEL, width=2)
    # podium: trapezoid
    d.polygon([(x + int(s * 0.18), y + int(s * 0.58)),
               (x + int(s * 0.82), y + int(s * 0.58)),
               (x + int(s * 0.90), y + int(s * 0.94)),
               (x + int(s * 0.10), y + int(s * 0.94))], fill=NAVY)
    # seal: gold star on the podium face
    sx, sy = x + s // 2, y + int(s * 0.76)
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=GOLD)
    d.text((sx, sy), "*", font=load(SANS_B, 22), fill=NAVY, anchor="mm")


def pic_mine(d, x, y, s):
    """Mine headframe and hard hat (Reko Diq attack)."""
    d.rectangle([x, y, x + s, y + s], fill=PANEL)
    # headframe: A-frame tower
    bx = x + int(s * 0.50)
    d.line([(bx - int(s * 0.30), y + int(s * 0.78)),
            (bx - int(s * 0.06), y + int(s * 0.14))], fill=INK, width=6)
    d.line([(bx + int(s * 0.30), y + int(s * 0.78)),
            (bx + int(s * 0.06), y + int(s * 0.14))], fill=INK, width=6)
    d.line([(bx - int(s * 0.24), y + int(s * 0.58)),
            (bx + int(s * 0.24), y + int(s * 0.58))], fill=INK, width=4)
    d.line([(bx - int(s * 0.17), y + int(s * 0.38)),
            (bx + int(s * 0.17), y + int(s * 0.38))], fill=INK, width=4)
    # wheel at the top
    d.ellipse([bx - 10, y + int(s * 0.06), bx + 10, y + int(s * 0.22)],
              outline=INK, width=4)
    # ground
    d.line([(x + int(s * 0.08), y + int(s * 0.80)),
            (x + int(s * 0.92), y + int(s * 0.80))], fill=INK, width=4)
    # hard hat
    hx, hy = x + int(s * 0.72), y + int(s * 0.90)
    d.pieslice([hx - 18, hy - 16, hx + 18, hy + 8], 180, 360, fill=GOLD)
    d.rectangle([hx - 24, hy - 2, hx + 24, hy + 4], fill=GOLD)


def pic_helmet(d, x, y, s):
    """Steel helmet with a falling arrow (Russian losses in Ukraine)."""
    d.rectangle([x, y, x + s, y + s], fill=PANEL)
    # helmet dome
    cx, cy = x + int(s * 0.42), y + int(s * 0.52)
    d.pieslice([cx - 34, cy - 30, cx + 34, cy + 30], 180, 360, fill=(74, 92, 66))
    d.rectangle([cx - 40, cy - 2, cx + 40, cy + 8], fill=(74, 92, 66))
    # chin strap
    d.line([(cx - 30, cy + 8), (cx - 22, cy + 30)], fill=INK, width=4)
    # falling arrow on the right
    ax = x + int(s * 0.82)
    d.line([(ax, y + int(s * 0.16)), (ax, y + int(s * 0.72))], fill=RED, width=6)
    d.polygon([(ax - 11, y + int(s * 0.58)), (ax + 11, y + int(s * 0.58)),
               (ax, y + int(s * 0.84))], fill=RED)
    # ground line
    d.line([(x + int(s * 0.10), y + int(s * 0.88)),
            (x + int(s * 0.68), y + int(s * 0.88))], fill=INK, width=3)


def pic_village(d, x, y, s):
    """Three huts, one burning (Nigeria Plateau attacks)."""
    d.rectangle([x, y, x + s, y + s], fill=PANEL)
    # ground
    d.line([(x + int(s * 0.06), y + int(s * 0.86)),
            (x + int(s * 0.94), y + int(s * 0.86))], fill=INK, width=4)
    # huts: wall + triangular roof
    for hx in (0.20, 0.50, 0.80):
        cx = x + int(s * hx)
        d.rectangle([cx - 16, y + int(s * 0.60), cx + 16, y + int(s * 0.86)],
                    fill=(196, 164, 120), outline=INK, width=2)
        d.polygon([(cx - 22, y + int(s * 0.60)), (cx, y + int(s * 0.40)),
                   (cx + 22, y + int(s * 0.60))], fill=RED)
    # flame over the middle hut
    fx, fy = x + s // 2, y + int(s * 0.30)
    d.polygon([(fx - 13, fy + 16), (fx - 4, fy + 2), (fx, fy - 12),
               (fx + 5, fy + 4), (fx + 13, fy + 16)], fill=ORANGE)
    d.polygon([(fx - 6, fy + 16), (fx - 1, fy + 6), (fx + 3, fy + 16)],
              fill=GOLD)


# --- the front page ----------------------------------------------------------

def build_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28
    CW = W - 2 * M

    # masthead
    mast = load(SERIF_B, 66)
    d.text((W // 2, 24), "THE WORLD TODAY", font=mast, fill=INK, anchor="ma")
    d.line([(M, 108), (W - M, 108)], fill=INK, width=3)
    d.line([(M, 114), (W - M, 114)], fill=INK, width=1)
    d.text((W // 2, 122), "SUNDAY 6 DECEMBER 2026",
           font=load(SANS_B, 21), fill=RED, anchor="ma")
    d.line([(M, 156), (W - M, 156)], fill=INK, width=2)

    # ---- lead story: the Fort Hood execution --------------------------------
    ly = 172
    pic_court(d, M, ly, 300)
    tx = M + 324
    tw = W - M - tx
    head_f = load(SERIF_B, 44)
    body_f = load(SANS_R, 21)
    y = ly + 4
    y = put_lines(d, tx, y, wrap_text(d, "FORT HOOD GUNMAN EXECUTED",
                                      head_f, tw), head_f, fill=NAVY, gap=50)
    body = ("Nidal Hasan was put to death by firing squad at Fort Hood "
            "on Saturday, the U.S. Army's first execution in 65 years. "
            "He killed 13 people at the Texas base in 2009.")
    y = put_lines(d, tx, y + 10, wrap_text(d, body, body_f, tw), body_f, gap=28)
    d.line([(M, 486), (W - M, 486)], fill=INK, width=2)

    # ---- six more stories: two columns, three rows --------------------------
    stories = [
        ("26 DIE IN CHINA TUNNEL FIRE",
         "A truck fire filled an expressway tunnel in eastern China "
         "with smoke. 26 people were killed.",
         pic_tunnel),
        ("HOUTHIS STRIKE AT RIYADH",
         "Yemen's Houthis fired on Riyadh and a Red Sea port. "
         "The Saudi-led coalition hit back at Sanaa.",
         pic_rocket),
        ("WALTZ TO BE PRESS SECRETARY",
         "Trump named U.N. Ambassador Mike Waltz as White House "
         "press secretary, starting 1 January.",
         pic_podium),
        ("8 KILLED AT PAKISTAN MINE",
         "Gunmen stormed Barrick's Reko Diq mine, killing 8 and "
         "taking hostages. All seven attackers died.",
         pic_mine),
        ("600,000 RUSSIANS KILLED",
         "Britain's spy chief says over 600,000 Russian troops have "
         "been killed in Ukraine.",
         pic_helmet),
        ("30 KILLED IN NIGERIA ATTACKS",
         "Gunmen killed more than 30 people in attacks across "
         "Plateau state, residents say.",
         pic_village),
    ]
    sh_f = load(SERIF_B, 24)
    sb_f = load(SANS_R, 18)
    col_w = (CW - 24) // 2
    row_h, row_gap = 148, 8
    gy = 502
    for i, (title, text, pic) in enumerate(stories):
        col, row = i % 2, i // 2
        x0 = M + col * (col_w + 24)
        y0 = gy + row * (row_h + row_gap)
        if col == 1:
            d.line([(M + col_w + 12, y0 + 4),
                    (M + col_w + 12, y0 + row_h - 4)], fill=FAINT, width=2)
        pic(d, x0, y0 + 6, 108)
        tx2 = x0 + 122
        tw2 = x0 + col_w - tx2
        y = y0 + 6
        y = put_lines(d, tx2, y, wrap_text(d, title, sh_f, tw2), sh_f, gap=28)
        put_lines(d, tx2, y + 2, wrap_text(d, text, sb_f, tw2), sb_f, gap=23)
        if row < 2:
            d.line([(M, y0 + row_h + 2), (W - M, y0 + row_h + 2)],
                   fill=FAINT, width=1)

    # ---- footer --------------------------------------------------------------
    fy = 968
    d.line([(M, fy), (W - M, fy)], fill=INK, width=2)
    d.text((W // 2, fy + 10),
           "ALSO TODAY: WAKE FOREST STUNS TO WIN ACC TITLE  •  FORTNITE DRAWS 19.4M PLAYERS",
           font=load(SANS_R, 16), fill=GREY, anchor="ma")

    img.save(OUT, format="PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    path = build_page()
    data = open(path, "rb").read()
    print(f"{path}: {len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}")
