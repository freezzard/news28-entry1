#!/usr/bin/env python3
"""Paint the 28 November 2026 world-news digest as one 1024x1024 PNG.

Deterministic: fixed fonts, fixed geometry, no clock, no network, no random.
Run: python3 build_paint.py  (writes entry.png next to this file)
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (246, 241, 229)
INK = (22, 22, 22)
SOFT = (74, 74, 66)
RED = (178, 38, 30)
NAVY = (22, 50, 79)
TEAL = (15, 107, 92)
GOLD = (176, 124, 18)
CARD = (255, 253, 247)
LINE = (190, 182, 164)
MAP_BG = (24, 52, 82)
MAP_LAND = (214, 204, 178)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font_at(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if current == "" else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current != "":
                lines.append(current)
            current = word
    if current != "":
        lines.append(current)
    return lines


def draw_center(draw, cx, y, text, font, fill):
    width = draw.textlength(text, font=font)
    draw.text((cx - width / 2, y), text, font=font, fill=fill)


def lon_to_x(lon):
    return 24 + (lon + 170.0) / 360.0 * 736.0


def lat_to_y(lat):
    return 246 + (75.0 - lat) / 130.0 * 80.0


def lonlat_polygon(points):
    return [(lon_to_x(lon), lat_to_y(lat)) for lon, lat in points]


CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 73), (-75, 72),
     (-60, 60), (-55, 47), (-65, 44), (-75, 35), (-80, 25), (-90, 20), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-140, 60), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 70), (-55, 76), (-65, 74)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10), (-40, -20),
     (-48, -28), (-58, -35), (-65, -40), (-70, -50), (-73, -40), (-75, -30), (-80, -15), (-80, 5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 58), (8, 57), (18, 56), (21, 55),
     (28, 60), (30, 70), (40, 68), (45, 60), (40, 50), (30, 45), (23, 40), (19, 42),
     (12, 44), (3, 42), (-2, 37)],
    [(-6, 35), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11),
     (48, 0), (40, -10), (35, -20), (32, -29), (25, -34), (18, -35), (12, -18),
     (9, 4), (0, 6), (-8, 5), (-15, 12), (-17, 15), (-16, 20), (-10, 30)],
    [(40, 68), (60, 70), (75, 73), (100, 77), (130, 72), (160, 70), (178, 66),
     (170, 60), (162, 58), (158, 52), (142, 50), (140, 40), (130, 35), (127, 33),
     (120, 25), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20),
     (80, 13), (75, 8), (70, 20), (65, 25), (58, 26), (52, 28), (48, 30), (44, 30), (40, 36)],
    [(113, -22), (114, -30), (115, -35), (125, -32), (130, -32), (137, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (146, -19), (142, -11), (137, -12),
     (132, -12), (126, -14), (122, -17), (118, -20)],
]

PINS = [
    (70.6, 34.8), (30.5, 50.4), (121.5, 25.0), (46.7, 24.6), (34.5, 31.5),
    (145.0, -37.8), (-3.7, 40.4), (13.4, 52.5), (-77.0, 38.9), (39.5, -3.3),
    (96.0, 21.0), (-59.0, -51.7),
]

CARDS = [
    ("AFGHANISTAN", "Disaster", "Blast beside Kunar school kills 10, wounds 110",
     "Depot blast by a school; most dead are students.", RED, "burst"),
    ("UKRAINE", "Conflict", "Russia claims record 1,246 drones downed overnight",
     "Kyiv offers a Black Sea ceasefire for food exports.", NAVY, "drone"),
    ("TAIWAN", "Politics", "Island votes as China sends 33 warplanes around it",
     "KMT holds Taipei; nuclear vote on the ballot.", TEAL, "ballot"),
    ("SAUDI ARABIA", "Conflict", "Houthi missile aimed at Riyadh intercepted",
     "Third weapon at the kingdom in 72 hours.", RED, "missile"),
    ("GAZA", "Conflict", "Strike kills two MSF staff outside Gaza clinic",
     "Charity: 17 of its staff now killed in Gaza.", RED, "cross"),
    ("AUSTRALIA", "Politics", "Conservatives sweep Victoria after 12 years",
     "Labor loses stronghold; Wilson to be premier.", TEAL, "flag"),
    ("SPAIN", "Politics", "Snap election on Sunday as right leads polls",
     "PP ahead of Socialists; Vox in third.", NAVY, "columns"),
    ("GERMANY", "Economy", "Record EUR 556bn budget passes Bundestag",
     "EUR 210bn borrowing, EUR 11.6bn Ukraine aid.", GOLD, "bars"),
    ("UNITED STATES", "Politics", "Trump calls US GDP figures fake, demands probe",
     "Q3 revised to 4.3% from 3.4%.", NAVY, "chart"),
    ("KENYA", "Justice", "Doomsday cult leader guilty over 123 deaths",
     "Mackenzie told followers to fast to death.", GOLD, "scales"),
    ("MYANMAR", "Conflict", "Airstrike on wedding venue kills about 20",
     "Witnesses: children among the dead.", RED, "rings"),
    ("ARGENTINA", "Law", "Court rejects bid to halt Falklands oil drilling",
     "Tribunal 18-3: no say on sovereignty.", TEAL, "drop"),
]

HEROES = [
    ("1  KUNAR, AFGHANISTAN", "SCHOOL BLAST KILLS 10",
     "Depot blast beside a school: 10 dead, 110 hurt."),
    ("2  UKRAINE WAR", "1,246 DRONES DOWNED",
     "Russia claims a record night; Kyiv offers a sea truce."),
    ("3  TAIWAN VOTES", "ELECTION UNDER JETS",
     "Local polls and a nuclear vote as 33 warplanes circle."),
]

NUMBERS = [
    ("1,246", "drones claimed downed"),
    ("10", "killed in Kunar blast"),
    ("110", "wounded in Kunar"),
    ("EUR 556bn", "German budget 2027"),
    ("4.3%", "US Q3 growth"),
    ("123", "Shakahola cult deaths"),
]

BRIEFS = [
    "PERU — Helicopter crashes in VRAEM valley; 8 killed, pilot survives.",
    "GULF OF OMAN — US disables ship Pacific Archer at Iran blockade.",
    "BLACK SEA — Ukraine says its drones sank Russian warship Merkury.",
    "ISRAEL — Netanyahu offers rotating premiership to Gadi Eisenkot.",
    "SOUTH SUDAN — Final day of voter registration for first election.",
    "WASHINGTON — Two American Airlines jets clip wingtips on the ground.",
    "TEL AVIV — Flydubai to restart Tel Aviv flights from early December.",
    "ISLAMABAD — Pakistan, Saudi Arabia, Turkiye reaffirm defence pact.",
    "BRAZIL — $5.5bn credits for firms hit by US tariffs; new minister.",
    "FRANCE — S&P cuts outlook as Germany passes its record budget.",
    "SOUTH KOREA — Exam AI-cheating crackdown uses body cams, detectors.",
    "CANARY ISLANDS — 8 dead found aboard a migrant boat near Spain.",
    "GREECE — Buys Israeli Spice bombs, Rampage missiles for F-16s.",
    "LEBANON — UN peacekeepers prepare to leave southern Lebanon.",
    "MIDDLE EAST — UN warns hunger will deepen as war and aid cuts bite.",
    "ARGENTINA — Congress bars central bank from printing money for govt.",
    "SOUTH CHINA SEA — China drives US ship away near Scarborough Shoal.",
    "NORWAY — Police blame Russian hackers for April dam malfunction.",
    "WORLD — Black Friday brings deal seekers out in force.",
    "HAITI — A foreign leader becomes the folk hero of a weary nation.",
]


def pictogram(draw, kind, x0, y0, size, color):
    cx = x0 + size // 2
    cy = y0 + size // 2
    if kind == "burst":
        for angle in range(0, 360, 30):
            rad = math.radians(angle)
            x1 = cx + int(7 * math.cos(rad))
            y1 = cy + int(7 * math.sin(rad))
            x2 = cx + int(24 * math.cos(rad))
            y2 = cy + int(24 * math.sin(rad))
            draw.line([(x1, y1), (x2, y2)], fill=color, width=3)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=color)
    elif kind == "drone":
        draw.rectangle([cx - 12, cy - 6, cx + 12, cy + 6], fill=color)
        for dx, dy in [(-16, -12), (16, -12), (-16, 12), (16, 12)]:
            draw.line([(cx, cy), (cx + dx, cy + dy)], fill=color, width=2)
            draw.ellipse([cx + dx - 6, cy + dy - 3, cx + dx + 6, cy + dy + 3],
                         outline=color, width=2)
    elif kind == "ballot":
        draw.rectangle([cx - 16, cy - 6, cx + 16, cy + 14], outline=color, width=3)
        draw.line([(cx - 18, cy - 6), (cx - 18, cy - 16), (cx + 18, cy - 16)],
                  fill=color, width=3)
        draw.line([(cx - 8, cy + 4), (cx - 2, cy + 10), (cx + 10, cy - 4)],
                  fill=color, width=3)
    elif kind == "missile":
        draw.line([(x0 + 6, y0 + size - 6), (cx, y0 + 8), (x0 + size - 6, y0 + size - 6)],
                  fill=color, width=3)
        draw.polygon([(cx - 6, y0 + 14), (cx + 6, y0 + 14), (cx, y0 + 2)], fill=color)
    elif kind == "cross":
        draw.rectangle([cx - 5, cy - 16, cx + 5, cy + 16], fill=color)
        draw.rectangle([cx - 16, cy - 5, cx + 16, cy + 5], fill=color)
    elif kind == "flag":
        draw.line([(cx - 10, cy - 18), (cx - 10, cy + 18)], fill=color, width=3)
        draw.polygon([(cx - 10, cy - 18), (cx + 16, cy - 12), (cx - 10, cy - 6)],
                     fill=color)
    elif kind == "columns":
        draw.rectangle([cx - 18, cy - 16, cx + 18, cy - 12], fill=color)
        for dx in [-14, -5, 4, 13]:
            draw.rectangle([cx + dx - 2, cy - 12, cx + dx + 2, cy + 10], fill=color)
        draw.rectangle([cx - 18, cy + 10, cx + 18, cy + 14], fill=color)
    elif kind == "bars":
        heights = [10, 18, 26, 34]
        for i, hh in enumerate(heights):
            bx = cx - 20 + i * 11
            draw.rectangle([bx, cy + 16 - hh, bx + 8, cy + 16], fill=color)
    elif kind == "chart":
        draw.line([(cx - 18, cy + 14), (cx - 6, cy + 2), (cx + 6, cy + 8),
                   (cx + 18, cy - 12)], fill=color, width=3)
        draw.polygon([(cx + 18, cy - 12), (cx + 10, cy - 12), (cx + 18, cy - 4)],
                     fill=color)
    elif kind == "scales":
        draw.line([(cx, cy - 16), (cx, cy + 14)], fill=color, width=3)
        draw.line([(cx - 16, cy - 12), (cx + 16, cy - 12)], fill=color, width=3)
        draw.arc([cx - 22, cy - 2, cx - 10, cy + 12], 0, 180, fill=color, width=2)
        draw.arc([cx + 10, cy - 2, cx + 22, cy + 12], 0, 180, fill=color, width=2)
    elif kind == "rings":
        draw.ellipse([cx - 16, cy - 8, cx + 2, cy + 10], outline=color, width=3)
        draw.ellipse([cx - 2, cy - 8, cx + 16, cy + 10], outline=color, width=3)
    else:
        draw.ellipse([cx - 6, cy - 14, cx + 6, cy + 2], fill=color)
        draw.polygon([(cx - 10, cy + 14), (cx + 10, cy + 14), (cx, cy + 2)], fill=color)


def paint():
    image = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(image)
    f_mast = font_at(SERIF_B, 46)
    f_date = font_at(SANS_B, 15)
    f_hero_k = font_at(SANS_B, 11)
    f_hero_t = font_at(SERIF_B, 19)
    f_hero_d = font_at(SANS, 12)
    f_card_tag = font_at(SANS_B, 10)
    f_card_t = font_at(SANS_B, 13)
    f_card_d = font_at(SANS, 11)
    f_num = font_at(SERIF_B, 22)
    f_num_l = font_at(SANS, 10)
    f_tally = font_at(SANS_B, 12)
    f_brief = font_at(SANS, 12)
    f_foot = font_at(SANS, 10)
    f_map_t = font_at(SANS_B, 12)
    f_map_l = font_at(SANS, 10)

    draw.rectangle([0, 0, W, 6], fill=RED)
    draw_center(draw, W // 2, 12, "THE WORLD TODAY", f_mast, INK)
    draw_center(draw, W // 2, 64, "SATURDAY  ·  28 NOVEMBER 2026", f_date, RED)
    draw.line([(14, 92), (W - 14, 92)], fill=INK, width=2)

    hero_y = 104
    hero_w = 326
    for i, hero in enumerate(HEROES):
        x0 = 14 + i * (hero_w + 8)
        draw.rectangle([x0, hero_y, x0 + hero_w, hero_y + 108], fill=CARD,
                       outline=LINE, width=1)
        draw.rectangle([x0, hero_y, x0 + hero_w, hero_y + 4], fill=RED)
        draw.text((x0 + 10, hero_y + 10), hero[0], font=f_hero_k, fill=RED)
        title_lines = wrap_text(draw, hero[1], f_hero_t, hero_w - 20)
        yy = hero_y + 28
        for line in title_lines:
            draw.text((x0 + 10, yy), line, font=f_hero_t, fill=INK)
            yy += 22
        dek_lines = wrap_text(draw, hero[2], f_hero_d, hero_w - 20)
        for line in dek_lines[:2]:
            draw.text((x0 + 10, yy + 6), line, font=f_hero_d, fill=SOFT)
            yy += 14

    map_y = 220
    draw.rectangle([14, map_y, W - 14, map_y + 112], fill=MAP_BG)
    draw.text((24, map_y + 6), "THE DAY ON THE MAP — 12 STORIES, EVERY CONTINENT",
              font=f_map_t, fill=(255, 255, 255))
    for continent in CONTINENTS:
        draw.polygon(lonlat_polygon(continent), fill=MAP_LAND)
    for i, pin in enumerate(PINS):
        px = lon_to_x(pin[0])
        py = lat_to_y(pin[1])
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                     outline=(255, 255, 255), width=2)
        num = str(i + 1)
        tw = draw.textlength(num, font=f_map_l)
        draw.text((px - tw / 2, py - 5), num, font=f_map_l, fill=(255, 255, 255))
    legend_left = ["1 Kunar blast", "2 Drone night", "3 Taiwan votes",
                   "4 Riyadh missile", "5 Gaza clinic", "6 Victoria"]
    legend_right = ["7 Spain polls", "8 Berlin budget", "9 GDP row",
                    "10 Shakahola", "11 Myanmar", "12 Falklands"]
    for i, item in enumerate(legend_left):
        draw.text((772, map_y + 26 + i * 13), item, font=f_map_l,
                  fill=(220, 226, 232))
    for i, item in enumerate(legend_right):
        draw.text((892, map_y + 26 + i * 13), item, font=f_map_l,
                  fill=(220, 226, 232))

    grid_y = 340
    card_w = 244
    card_h = 100
    for idx, card in enumerate(CARDS):
        row = idx // 4
        col = idx % 4
        x0 = 14 + col * (card_w + 8)
        y0 = grid_y + row * (card_h + 8)
        draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=CARD,
                       outline=LINE, width=1)
        thumb = card[4]
        draw.rectangle([x0, y0, x0 + 56, y0 + card_h], fill=thumb)
        pictogram(draw, card[5], x0 + 4, y0 + 26, 48, (255, 255, 255))
        num = str(idx + 1)
        draw.text((x0 + 22, y0 + 4), num, font=f_card_tag, fill=(255, 255, 255))
        tx = x0 + 64
        draw.text((tx, y0 + 5), card[0] + "  ·  " + card[1], font=f_card_tag,
                  fill=card[4])
        title_lines = wrap_text(draw, card[2], f_card_t, card_w - 78)
        yy = y0 + 21
        for line in title_lines[:2]:
            draw.text((tx, yy), line, font=f_card_t, fill=INK)
            yy += 15
        dek_lines = wrap_text(draw, card[3], f_card_d, card_w - 78)
        for line in dek_lines[:2]:
            draw.text((tx, yy), line, font=f_card_d, fill=SOFT)
            yy += 13

    strip_y = 664
    draw.rectangle([14, strip_y, W - 14, strip_y + 56], fill=NAVY)
    draw.text((24, strip_y + 6), "THE DAY IN NUMBERS", font=f_tally,
              fill=(255, 255, 255))
    seg_w = (W - 28) // 6
    for i, item in enumerate(NUMBERS):
        cx = 14 + seg_w * i + seg_w // 2
        draw_center(draw, cx, strip_y + 22, item[0], f_num, (255, 214, 90))
        draw_center(draw, cx, strip_y + 44, item[1], f_num_l, (220, 226, 232))

    tally_y = 728
    draw.text((14, tally_y), "REGIONS  Europe 9 · Asia 8 · Middle East 6 · Africa 4 · "
              "N. America 3 · S. America 3 · Oceania 1 · World 2",
              font=f_tally, fill=INK)
    draw.text((14, tally_y + 17), "FIELDS  Politics 11 · Conflict 9 · Disaster 3 · "
              "Economy 4 · Justice 3 · Law 2 · Society 2 · Science & Tech 2",
              font=f_tally, fill=INK)

    brief_y = 768
    draw.line([(14, brief_y - 4), (W - 14, brief_y - 4)], fill=INK, width=2)
    draw.text((14, brief_y), "THE REST OF THE DAY — 20 MORE STORIES",
              font=f_tally, fill=RED)
    col_w = 492
    for i, brief in enumerate(BRIEFS):
        col = i // 10
        row = i % 10
        bx = 14 + col * (col_w + 8)
        by = brief_y + 20 + row * 21
        label = str(i + 1) + "."
        draw.text((bx, by), label, font=f_brief, fill=RED)
        draw.text((bx + 22, by), brief, font=f_brief, fill=INK)

    draw.line([(14, 998), (W - 14, 998)], fill=INK, width=1)
    draw.text((14, 1004), "36 stories · Sources: AP, Reuters, AFP, BBC, public wires, "
              "28 Nov 2026 · One image, one day.",
              font=f_foot, fill=SOFT)
    draw.text((W - 14 - draw.textlength("make.fun · news-image-20261128", font=f_foot),
               1004), "make.fun · news-image-20261128", font=f_foot, fill=SOFT)
    image.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    paint()
