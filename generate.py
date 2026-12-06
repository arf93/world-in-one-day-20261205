#!/usr/bin/env python3
"""World in One Day - Saturday 5 December 2026.

Renders entry.png (1024x1024) for make.fun news-image-20261205.
Written fresh in the 5 Dec build session (not copied from any earlier
build): same proven layout DNA (giant date, count line, UTC strip, 3 hero
+ 10 minor picture cards, world map + legend, numbered index, 6 big
numbers, explicit DATE CHECK, per-story CONFIRMED/OFFICIAL/REPORTED
labels, white/cream background), with all 43 stories first reported on
Saturday 5 Dec 2026 (each with a named 5 Dec source in STORIES.md).
Scenes are generated realistic illustrations (scenes/*.png, one art
direction); layout, map, index, numbers and DATE CHECK are drawn by this
program. Deterministic: same code + same scene files = same entry.png
bytes.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (251, 246, 236)
PAPER = (255, 253, 247)
INK = (26, 26, 26)
GREY = (90, 88, 82)
RED = (178, 38, 30)
NAVY = (31, 78, 121)
GOLD = (201, 162, 39)
SEA = (168, 205, 224)
LAND = (232, 220, 195)
LAND_LINE = (150, 135, 105)
GREEN = (46, 125, 50)
ORANGE = (230, 120, 30)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FB = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
FR = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SB = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SR = os.path.join(FONT_DIR, "DejaVuSerif.ttf")

SCENES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes")
_SCENE_CACHE = {}

def paste_scene(img, name, x, y, w, h):
    """Paste a generated scene, center-cropped to the card aspect."""
    if name not in _SCENE_CACHE:
        _SCENE_CACHE[name] = Image.open(
            os.path.join(SCENES_DIR, name)).convert("RGB")
    im = _SCENE_CACHE[name]
    iw, ih = im.size
    s = max(w / iw, h / ih)
    im2 = im.resize((int(iw * s) + 1, int(ih * s) + 1), Image.LANCZOS)
    cx = (im2.width - w) // 2
    cy = (im2.height - h) // 2
    img.paste(im2.crop((cx, cy, cx + w, cy + h)), (x, y))

def font(bold, size, serif=False):
    if serif:
        return ImageFont.truetype(SB if bold else SR, size)
    return ImageFont.truetype(FB if bold else FR, size)


def wrap(d, text, f, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def center(d, y, text, f, fill, x0=0, x1=W):
    d.text(((x0 + x1) / 2, y), text, font=f, fill=fill, anchor="ma")


def chip(d, x, y, text, fill=RED):
    """Small label chip; returns width used."""
    f = font(True, 11)
    w = int(d.textlength(text, font=f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 17], radius=8, fill=fill)
    d.text((x + 6, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def banner(d, x, y, text, fill=RED, size=11):
    """In-picture banner (winner style): red bar, white bold text."""
    f = font(True, size)
    w = int(d.textlength(text, font=f)) + 14
    d.rectangle([x, y, x + w, y + size + 8], fill=fill)
    d.text((x + 7, y + 4), text, font=f, fill=(255, 255, 255))
    return w


def banner_r(d, x1, y, text, fill=RED, size=11):
    """Banner right-anchored at x1."""
    f = font(True, size)
    w = int(d.textlength(text, font=f)) + 14
    return banner(d, x1 - w, y, text, fill, size)


def chip_r(d, x1, y, text, fill=RED, size=9):
    """Chip right-anchored at x1 (overlaid on picture tops)."""
    f = font(True, size)
    w = int(d.textlength(text, font=f)) + 12
    d.rounded_rectangle([x1 - w, y, x1, y + size + 6], radius=7, fill=fill)
    d.text((x1 - w + 6, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def pic_label(d, x, y, text, size=9):
    """In-picture place label: dark text on a pale strip."""
    f = font(True, size)
    w = int(d.textlength(text, font=f)) + 10
    d.rectangle([x, y, x + w, y + size + 6], fill=(255, 253, 247))
    d.rectangle([x, y, x + w, y + size + 6], outline=NAVY, width=1)
    d.text((x + 5, y + 3), text, font=f, fill=NAVY)
    return w


def legend(d, y, items, x1=1014):
    """Region legend, right-aligned on one line: coloured dot + count."""
    f = font(True, 10)
    x = x1
    for col, label in reversed(items):
        tw = int(d.textlength(label, font=f))
        x -= tw
        d.text((x, y), label, font=f, fill=(60, 60, 58))
        x -= 12
        d.ellipse([x, y + 1, x + 8, y + 9], fill=col)
        x -= 14
    return x


# ---- simplified world map (lon, lat polygons) ----
CONTINENTS = [
    # North America
    [(-168, 66), (-163, 70), (-156, 71), (-148, 70), (-140, 70), (-132, 70),
     (-126, 71), (-120, 73), (-114, 73), (-108, 73), (-102, 73), (-97, 74),
     (-94, 73), (-92, 71), (-90, 68), (-87, 64), (-85, 60), (-82, 56),
     (-79, 55), (-77, 58), (-78, 62), (-80, 66), (-82, 69), (-85, 72),
     (-88, 74), (-85, 76), (-82, 76), (-80, 73), (-77, 71), (-74, 72),
     (-71, 70), (-68, 66), (-65, 62), (-61, 58), (-56, 53), (-53, 48),
     (-55, 44), (-59, 44), (-64, 44), (-68, 43), (-70, 42), (-74, 39),
     (-76, 36), (-79, 33), (-81, 27), (-82, 28), (-84, 30), (-88, 30),
     (-91, 29), (-95, 29), (-97, 26), (-97, 22), (-95, 19), (-92, 16),
     (-89, 14), (-86, 12), (-83, 10), (-80, 8), (-79, 9), (-81, 12),
     (-84, 14), (-87, 15), (-90, 14), (-92, 15), (-95, 16), (-97, 17),
     (-100, 18), (-103, 19), (-106, 21), (-109, 23), (-111, 25), (-114, 28),
     (-116, 31), (-118, 33), (-121, 35), (-123, 38), (-124, 42), (-124, 46),
     (-126, 49), (-129, 52), (-133, 55), (-137, 58), (-142, 60), (-147, 61),
     (-152, 58), (-157, 58), (-161, 58), (-165, 60), (-168, 66)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 70), (-30, 76), (-55, 78), (-60, 74)],
    # South America
    [(-80, 10), (-77, 7), (-75, 4), (-72, 1), (-70, -2), (-64, -4),
     (-58, -5), (-52, -4), (-47, -2), (-42, -3), (-38, -5), (-35, -8),
     (-35, -13), (-37, -18), (-39, -23), (-42, -27), (-46, -30), (-49, -32),
     (-53, -33), (-57, -36), (-60, -39), (-63, -41), (-65, -44), (-66, -47),
     (-68, -50), (-70, -52), (-72, -54), (-74, -52), (-73, -48), (-73, -43),
     (-73, -37), (-72, -31), (-71, -25), (-70, -20), (-70, -16), (-74, -14),
     (-77, -11), (-80, -6), (-81, -2), (-80, 3), (-80, 8)],
    # Europe
    [(-10, 36), (-9, 39), (-9, 42), (-6, 44), (-3, 46), (-1, 49), (1, 51),
     (4, 52), (7, 54), (9, 56), (11, 57), (14, 56), (18, 56), (20, 58),
     (23, 59), (25, 62), (27, 65), (29, 68), (31, 70), (34, 69), (38, 68),
     (41, 66), (42, 63), (40, 60), (38, 57), (35, 55), (32, 53), (29, 51),
     (26, 49), (24, 47), (22, 45), (20, 44), (18, 42), (16, 40), (14, 39),
     (12, 38), (10, 37), (7, 38), (4, 37), (1, 36), (-2, 37), (-5, 36),
     (-8, 37), (-10, 36)],
    # Africa
    [(-17, 15), (-16, 20), (-15, 25), (-13, 28), (-10, 31), (-6, 34),
     (-2, 35), (3, 37), (9, 37), (13, 35), (18, 33), (22, 33), (26, 32),
     (30, 31), (33, 30), (35, 28), (37, 24), (39, 20), (41, 16), (43, 12),
     (46, 11), (50, 11), (51, 10), (48, 6), (45, 1), (42, -4), (40, -9),
     (38, -14), (36, -19), (34, -24), (32, -28), (29, -31), (26, -34),
     (22, -35), (19, -34), (17, -31), (15, -27), (13, -21), (12, -16),
     (11, -10), (10, -4), (9, 2), (7, 4), (3, 6), (-1, 5), (-6, 5),
     (-10, 7), (-13, 9), (-15, 11), (-17, 15)],
    # Asia
    [(35, 68), (40, 70), (46, 71), (53, 71), (60, 72), (67, 73), (74, 74),
     (81, 75), (88, 75), (95, 76), (102, 76), (109, 76), (116, 75),
     (123, 74), (130, 73), (137, 72), (144, 71), (151, 70), (157, 69),
     (162, 67), (169, 66), (178, 65), (172, 64), (166, 61), (160, 59),
     (156, 55), (152, 51), (148, 46), (144, 42), (141, 39), (138, 36),
     (134, 34), (131, 33), (128, 34), (126, 36), (124, 39), (121, 37),
     (120, 33), (119, 29), (117, 25), (113, 22), (110, 20), (107, 16),
     (105, 11), (102, 8), (100, 5), (99, 9), (97, 14), (95, 17), (93, 20),
     (91, 22), (89, 22), (87, 20), (85, 19), (83, 17), (81, 14), (79, 10),
     (77, 9), (76, 12), (74, 17), (72, 20), (70, 22), (68, 24), (66, 25),
     (63, 25), (60, 25), (57, 26), (54, 27), (51, 28), (49, 30), (47, 31),
     (45, 31), (43, 32), (41, 34), (39, 36), (37, 36), (35, 36), (35, 40),
     (37, 44), (39, 48), (41, 52), (42, 56), (43, 60), (42, 64), (40, 67),
     (38, 69), (35, 68)],
    # Australia
    [(113, -22), (114, -28), (115, -33), (117, -35), (120, -34), (124, -33),
     (128, -32), (131, -32), (134, -33), (136, -35), (139, -37), (141, -38),
     (144, -38), (147, -39), (149, -37), (151, -35), (153, -32), (153, -28),
     (151, -24), (148, -20), (146, -19), (143, -15), (142, -11), (140, -12),
     (137, -12), (135, -13), (132, -12), (130, -13), (127, -14), (124, -16),
     (121, -18), (118, -20), (115, -21), (113, -22)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 37), (141, 40), (142, 44),
     (140, 43), (138, 38), (135, 34), (132, 33)],
    # Indonesia
    [(95, 5), (98, 3), (100, 0), (103, -3), (106, -6), (110, -7), (114, -8),
     (118, -9), (122, -10), (126, -9), (130, -6), (134, -4), (138, -5),
     (141, -8), (140, -4), (137, -1), (134, 0), (131, 1), (128, 2),
     (125, 1), (122, 0), (119, 0), (116, 1), (113, 2), (110, 3), (107, 1),
     (104, 0), (100, 4), (95, 5)],
    # Philippines
    [(120, 18), (122, 18), (122, 15), (121, 13), (120, 11), (122, 10),
     (124, 11), (124, 13), (122, 16), (120, 18)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (46, -24), (44, -25),
     (43, -21), (43, -17), (44, -16)],
    # New Zealand
    [(167, -45), (170, -42), (174, -40), (177, -38), (175, -36),
     (173, -35), (168, -44)],
]

COUNTRY_LABELS = [
    ("USA", -100, 42), ("CANADA", -105, 58), ("MEXICO", -96, 18),
    ("BRAZIL", -52, -10), ("ARGENTINA", -64, -34),
    ("RUSSIA", 95, 62), ("NIGERIA", 8, 9),
    ("INDIA", 80, 8), ("CHINA", 98, 30),
    ("JAPAN", 138, 37), ("AUSTRALIA", 128, -22), ("INDONESIA", 118, -2),
]

# Story counts per region (43 stories): Europe WE 9 + EE 0 = 9,
# Asia EA 10 + SA 1 = 11, Middle East 4, Africa 1,
# N. America 11, Oceania 3, Global 4.
LEGEND = [
    ((31, 78, 121), "Europe 9"),
    ((46, 125, 50), "Asia 11"),
    ((178, 38, 30), "Middle East 4"),
    ((201, 162, 39), "Africa 1"),
    ((60, 60, 60), "N. America 11"),
    ((43, 108, 160), "Oceania 3"),
    ((120, 120, 120), "Global 4"),
]

# (number, lon, lat) pins for the 13 picture-card stories.
# dx, dy nudge the drawn pin away from its true spot (leader line
# connects them) so crowded US West Coast / East Asia pins do not overlap.
PINS = [
    (1, 119.6, 27.3, -10, -8), (2, -112.1, 33.4, 12, -10),
    (3, -118.8, 34.3, -14, 12), (4, 46.7, 24.7, 0, 0),
    (5, 121.5, 23.5, 12, 8), (6, -77.0, 38.9, 0, 10),
    (7, -122.4, 37.8, -16, -12), (8, 151.2, -33.9, 10, -8),
    (9, 175.6, -41.2, 0, 0), (10, -97.8, 31.1, 0, 0),
    (11, -77.0, 38.9, 14, -10), (12, -16.6, 13.5, 0, 0),
    (13, 145.1, -37.9, -10, 8),
]


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=SEA, outline=NAVY, width=1)
    lon0, lon1, lat0, lat1 = -180, 180, 85, -60

    def px(lon, lat):
        x = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
        y = y0 + (lat0 - lat) / (lat0 - lat1) * (y1 - y0)
        return (x, y)

    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    lf = font(True, 11)
    for name, lon, lat in COUNTRY_LABELS:
        x, y = px(lon, lat)
        d.text((x, y), name, font=lf, fill=(70, 70, 66), anchor="mm")
    for num, lon, lat, dx, dy in PINS:
        x, y = px(lon, lat)
        if dx or dy:
            d.line([x, y, x + dx, y + dy], fill=(178, 38, 30), width=1)
            x, y = x + dx, y + dy
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=RED, outline=(255, 255, 255), width=1)
        d.text((x, y - 1), str(num), font=font(True, 10), fill=(255, 255, 255), anchor="mm")


# ---- content ----
HEROES = [
    ("EA", "CONFIRMED", "Fujian tunnel fire kills 26",
     "FUDING, FUJIAN · SAT 5 DEC 2026", "hero1-fujian.png"),
    ("NA", "CONFIRMED", "TSMC: Arizona total is $265bn, not $365bn",
     "PHOENIX, ARIZONA · SAT 5 DEC 2026", "hero2-tsmc.png"),
    ("NA", "CONFIRMED", "Trump seeks $1.5 trillion defence budget",
     "SIMI VALLEY, CALIFORNIA · FRI EVENING", "hero3-reagan.png"),
]

MINORS = [
    ("ME", "CONFIRMED", "Houthi missile downed over Riyadh, 3rd night", "minor04-riyadh.png"),
    ("EA", "CONFIRMED", "China coastguard patrols east of Taiwan", "minor05-taiwan.png"),
    ("NA", "CONFIRMED", "Huang said 'I don't know' 260 times", "minor06-huang.png"),
    ("GL", "REPORTED", "OpenAI claims Poincaré 4D disproof", "minor07-poincare.png"),
    ("OC", "CONFIRMED", "Australia heatwave, bushfire risk high", "minor08-sydney.png"),
    ("OC", "OFFICIAL", "NZ recount confirms Labour in Wairarapa", "minor09-nz.png"),
    ("NA", "CONFIRMED", "Army prepares Fort Hood execution", "minor10-hasan.png"),
    ("NA", "CONFIRMED", "Waltz named press secretary", "minor11-waltz.png"),
    ("AF", "CONFIRMED", "Gambia votes, Barrow seeks 3rd term", "minor12-gambia.png"),
    ("OC", "CONFIRMED", "Niemann leads Australian Open by four", "minor13-golf.png"),
]

INDEX = [
    "14 Duterte trial resumes Mon, 3rd witness",
    "15 HCMC eatery blast injures 6",
    "16 Singapore–Malaysia retreat in Ipoh",
    "17 Narang takes charge as IOA chief",
    "18 Ex-Japan FM blames Tokyo for China rift",
    "19 Tallinn: AI 'extinction in years' risk",
    "20 NHS surgeon sacked over 7 deaths",
    "21 Reform mayor Campbell quits party",
    "22 ICE agent shoots man in San Antonio",
    "23 Pelosi slams Trump over jobs report",
    "24 WSJ: Nvidia scandal lifts China hawks",
    "25 Iran warns US blockade helpers",
    "26 US Marshals back HK crime fight",
    "27 CERN glimpses instantons, maybe",
    "28 M6.1 quake, southern East Pacific Rise",
    "29 Russian helicopter near Senkakus",
    "30 UK frees £1.2bn miners' pensions",
    "31 Doha Forum opens; Guterres honoured",
    "32 Ducks beat Kraken 7-4; Gauthier 25th",
    "33 NI misses Euros + Tour de France",
    "34 Monet died 100 years ago today",
    "35 Hayes defends US after Jamaica loss",
    "36 Iran, US trade demands; mediation bid",
    "37 Mirziyoyeva leads Uzbek ruling party",
    "38 Japan weighs $18.8bn household aid",
    "39 Trump renames forest for John Wayne",
    "40 Toone's England comeback",
    "41 Pension sites back after cyber-attack",
    "42 Girl dies in Channel crossing bid",
    "43 Hemsworth charged at by man at event",
]

NUMBERS = [
    ("26", "Fujian tunnel fire deaths"),
    ("$265BN", "TSMC Arizona total"),
    ("$1.5T", "Trump defence budget ask"),
    ("260", "Huang 'I don't know' count"),
    ("100", "Years since Monet died"),
    ("25", "Gauthier's record goals"),
]

TIMELINE = [
    ("00:26", "Huang transcript"),
    ("02:38", "Australia heatwave"),
    ("03:33", "OpenAI Poincaré claim"),
    ("04:36", "Waltz named"),
    ("04:38", "NZ recount"),
    ("05:45", "CERN instantons"),
]


def render(path):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # ---- masthead: giant date is the largest element (serif, like a paper) ----
    center(d, 8, "THE WORLD IN ONE DAY", font(True, 26), RED)
    center(d, 40, "SATURDAY", font(True, 40, serif=True), INK)
    center(d, 80, "5 DECEMBER 2026", font(True, 84, serif=True), INK)
    d.line([80, 172, W - 80, 172], fill=RED, width=3)
    center(d, 178, "43 STORIES · 7 REGIONS · 16 FIELDS · ONE DAY", font(True, 22), NAVY)

    # ---- UTC timeline strip ----
    d.rectangle([10, 206, 1014, 240], fill=NAVY)
    tf = font(True, 12)
    lf = font(False, 12)
    x = 22
    for t, label in TIMELINE:
        w = d.textlength(t, font=tf)
        d.text((x, 216), t, font=tf, fill=(255, 214, 90))
        d.text((x + w + 6, 216), label, font=lf, fill=(255, 255, 255))
        x += w + 6 + d.textlength(label, font=lf) + 16
    if x < 920:
        d.text((1014 - 8, 216), "TIMES UTC", font=tf, fill=(255, 214, 90), anchor="ra")

    # ---- heroes ----
    hy, hh, hw = 250, 258, 328
    for i, (region, label, title, dateline, scene) in enumerate(HEROES):
        x = 10 + i * (hw + 10)
        d.rounded_rectangle([x, hy, x + hw, hy + hh], radius=10,
                            fill=PAPER, outline=(200, 190, 170), width=1)
        paste_scene(img, scene, x + 6, hy + 6, hw - 12, 138)
        chip(d, x + 12, hy + 152, region + " · " + label)
        lines = wrap(d, title, font(True, 20, serif=True), hw - 24)
        ty = hy + 176
        for ln in lines[:2]:
            d.text((x + 12, ty), ln, font=font(True, 20, serif=True), fill=INK)
            ty += 24
        d.text((x + 12, hy + hh - 20), dateline, font=font(True, 11), fill=NAVY)

    # ---- minor picture cards (2 rows of 5) ----
    mw, mh = 194, 100
    for i, (region, label, title, scene) in enumerate(MINORS):
        row, col = divmod(i, 5)
        x = 10 + col * (mw + 10)
        y = 516 + row * (mh + 4)
        d.rounded_rectangle([x, y, x + mw, y + mh], radius=8,
                            fill=PAPER, outline=(200, 190, 170), width=1)
        paste_scene(img, scene, x + 4, y + 4, mw - 8, 56)
        chip_r(d, x + mw - 8, y + 4, region + " · " + label)
        lines = wrap(d, title, font(True, 12, serif=True), mw - 16)
        ty = y + 64
        for ln in lines[:2]:
            d.text((x + 8, ty), ln, font=font(True, 12, serif=True), fill=INK)
            ty += 14

    # ---- map + numbered index ----
    d.text((10, 724), "THE WORLD — WHERE IT HAPPENED", font=font(True, 15), fill=NAVY)
    legend(d, 725, LEGEND)
    draw_map(d, 10, 744, 470, 880)
    idx_f = font(False, 10)
    col_x = [480, 752]
    for i, item in enumerate(INDEX):
        col, row = divmod(i, 15)
        d.text((col_x[col], 746 + row * 9.0), item, font=idx_f, fill=INK)

    # ---- the day in numbers ----
    center(d, 884, "THE DAY IN NUMBERS", font(True, 16, serif=True), RED)
    for i, (num, label) in enumerate(NUMBERS):
        x = 10 + i * 169
        d.rectangle([x, 904, x + 159, 948], fill=PAPER, outline=(200, 190, 170), width=1)
        center(d, 906, num, font(True, 26, serif=True), INK, x, x + 159)
        lines = wrap(d, label, font(False, 10), 149)
        ty = 932
        for ln in lines[:1]:
            center(d, ty, ln, font(False, 10), GREY, x, x + 159)

    # ---- DATE CHECK (full explanatory sentence) ----
    d.rounded_rectangle([10, 954, 1014, 1006], radius=8,
                        outline=RED, width=2, fill=(255, 240, 238))
    center(d, 958, "DATE CHECK — SATURDAY 5 DECEMBER 2026: ALL 43 STORIES ARE FROM TODAY",
           font(True, 14), RED)
    dc_text = ("Left out — first reported before Sat: "
               "4 Dec: Bitcoin $42k crash · payrolls −6k · Reko Diq · "
               "Papua toll 62 · RBI hike 6% · Yoon 23y · Bolton jailed · "
               "Lagarde WEF · F-16 down · Shiveluch · cyborg insects · "
               "Takaichi funds · 3 Dec: Sarov blast · Kenya boats · "
               "2 Dec: Gukesh G7 · 26 Nov: Japan bullying · 26 Oct: "
               "gorillas · 18 Nov: blue suckers.")
    dc_lines = wrap(d, dc_text, font(False, 10), 980)
    ty = 976
    for ln in dc_lines[:2]:
        center(d, ty, ln, font(False, 10), INK)
        ty += 12

    # ---- sources footer ----
    center(d, 1010,
           "All 43 stories are from Sat 5 Dec 2026. "
           "CONFIRMED 2+ outlets · REPORTED one outlet. "
           "Sources: Reuters, AP, BBC, CBS, Xinhua, SCMP, WSJ, Japan Times, "
           "Al Jazeera, Guardian, QNA, USGS · Original illustrations",
           font(False, 9), GREY)

    img.save(path, "PNG", optimize=True)
    return path


def main():
    out = os.environ.get("OUTPUT_PATH", "entry.png")
    render(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
