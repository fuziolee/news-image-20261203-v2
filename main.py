#!/usr/bin/env python3
"""One day of world news, one picture - 3 December 2026 (v2 rescue).

Fresh renderer written from scratch for make.fun news-image-20261203.
Broadsheet front page: 50 dated + sourced stories, 7 regions, 4 hero stories
with hand-drawn scenes, a numbered world map, a UTC timeline, 12 brief
stories with drawn icons, and 34 one-liners. Deterministic: two renders
must be byte-identical.

Written without reading any v1 code and without copying any v1 file.
"""
import hashlib
import io
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 24                      # outer margin
CW = W - 2 * M              # 976 content width

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PAPER = (253, 252, 246)
INK = (17, 17, 17)
RED = (166, 25, 46)
NAVY = (20, 52, 95)
GREY = (102, 102, 102)
RULE = (150, 150, 150)
SEA = (215, 229, 238)
LAND = (239, 227, 200)
LAND_EDGE = (120, 110, 85)

def F(path, size):
    return ImageFont.truetype(path, size)

# ---------------------------------------------------------------- data
# Heroes: (num, region, headline, body, source)
HEROES = [
    (1, "MIDDLE EAST",
     "TANKER HITS MINE IN HORMUZ",
     "An oil tanker explodes on a sea mine leaving the Strait of Hormuz; "
     "the IRGC navy says the ship left covertly under US air cover.",
     "REUTERS"),
    (2, "EUROPE",
     "RUSSIA HITS KYIV SHOPPING CENTRE",
     "Four are killed as a Russian strike hits a mall roof in Kyiv; "
     "25 die across Ukraine and the German embassy is damaged.",
     "BBC / REUTERS"),
    (3, "AMERICAS",
     "SENATE PASSES EPSTEIN FILES BILL",
     "The US Senate unanimously passes the Epstein Files Transparency Act "
     "II, a day after the House voted 419-4. It now goes to "
     "President Trump for signature.",
     "AP"),
    (4, "GLOBAL",
     "NSA WARNS AI CAN CRACK ENCRYPTION",
     "NSA warns AI advances threaten encryption; it urges a rush to "
     "post-quantum crypto. Bitcoin plunges 14% to near $52,000.",
     "BBC / INVESTOPEDIA"),
]

# Small stories: (num, region, headline, summary, source, icon key)
SMALL = [
    (5, "MIDDLE EAST", "EISENKOT BID REVIVES",
     "Six lawmakers break with Bennett to back PM-elect Eisenkot.",
     "REUTERS", "ballot"),
    (6, "EUROPE", "DENMARK JOINS FRENCH NUCLEAR UMBRELLA",
     "Frederiksen signs a deterrence pact with Macron in Paris.",
     "REUTERS", "atom"),
    (7, "EUROPE", "NOBEL PEACE CHAIR OUSTED",
     "Labour removes Frydnes, a first in the prize's 125 years.",
     "BBC", "medal"),
    (8, "ASIA", "NEPAL DECLARES 3,915 FLOOD DEAD",
     "August glacial flood toll rises to 5,366 after declaration.",
     "BBC / KYODO", "flood"),
    (9, "ASIA", "PAPUA RIOT TOLL RISES TO 10",
     "Four more die in Nduga unrest over independence anniversary.",
     "REUTERS", "megaphone"),
    (10, "ASIA", "KIM ENDS FIRST CHINA STATE VISIT",
     "Kim and Xi pledge closer ties and cross-border links.",
     "REUTERS", "flags"),
    (11, "AMERICAS", "HUANG FACES SENATE OVER CHINA CHIPS",
     "Nvidia chief testifies after chips were smuggled to China.",
     "AP", "chip"),
    (12, "AMERICAS", "HAITI DEPLOYS SALVADORAN TROOPS",
     "Soldiers join the operation against gangs holding Carrefour.",
     "AFP", "helmet"),
    (13, "AFRICA", "100+ FEARED DEAD OFF MAURITANIA",
     "Migrant boat bound for the Canary Islands sinks.",
     "UN NEWS", "boat"),
    (14, "AFRICA", "HAKIMI KEEPS AFRICAN CROWN",
     "Morocco captain wins CAF Player of the Year again.",
     "CAF", "ball"),
    (15, "OCEANIA", "AUSTRALIA'S FIRST SUMMER HEATWAVE",
     "Sydney faces 35C with health warnings across NSW.",
     "SMH", "sun"),
    (16, "GLOBAL", "EL NINO STRONGEST ON RECORD",
     "WMO: strongest since records began in the 1950s.",
     "BBC", "globe"),
]

# One-liners: (num, region code, headline) -- every one exactly one line.
ONELINERS = [
    (17, "ME", "UBL CUT OFF OVER IRAN SANCTIONS"),
    (18, "GL", "NVIDIA CHIPS TRAINED IRAN AI"),
    (19, "AM", "ARMY: RADAR MISSED KILLER DRONE"),
    (20, "EU", "ZELENSKYY BEGS FOR AIR DEFENCES"),
    (21, "EU", "RUSSIA HITS 2 ARMS SHIPS: ODESA"),
    (22, "EU", "RUBIO: UKRAINE WAR COULD SPREAD"),
    (23, "AM", "CANADA: FATIGUE NOT AN OPTION"),
    (24, "GL", "VATICAN: CHURCH FAILING VICTIMS"),
    (25, "ME", "HOUTHI DEBRIS WOUNDS 4: RIYADH"),
    (26, "ME", "SYRIA ELIGIBLE FOR US ARMS AID"),
    (27, "AM", "TOP COURT SPLIT ON WEAPONS BANS"),
    (28, "AM", "CANADA EXPORT SYSTEM HACKED"),
    (29, "EU", "UK PROBES AI HACK ON PENSIONS"),
    (30, "AM", "CISA: PATCH EXPLOITED SERVER"),
    (31, "GL", "BAD BUNNY TOPS WRAPPED 5TH TIME"),
    (32, "GL", "GOOGLE LAUNCHES GEMINI 4 LIVE"),
    (33, "AM", "SALESFORCE SLIDES 9% ON OUTLOOK"),
    (34, "AM", "SNOWFLAKE JUMPS 8.5% ON RESULTS"),
    (35, "AM", "US LAYOFFS HIT 75,321 IN NOV"),
    (36, "AM", "FED SEEN HIKING ABOVE 4% IN DEC"),
    (37, "GL", "GOLD NEARS $3,800; OIL SLIDES"),
    (38, "AF", "S. SUDAN PARTIES THREAT BOYCOTT"),
    (39, "AF", "CUEIBET TOLL RISES TO 23"),
    (40, "AF", "UN: PROTECT S. SUDAN AID ACCESS"),
    (41, "AF", "RWANDA HIV JAB: 2 SHOTS A YEAR"),
    (42, "AF", "US PLANS $129M BURUNDI AID"),
    (43, "AF", "JOSE CHAMELEONE DIES AT 47"),
    (44, "AF", "BOTSWANA: 40 ELEPHANTS DIE"),
    (45, "AF", "UAE QUITS QUAD ON SUDAN"),
    (46, "AS", "CHINA TESTS NEW SPACE WEAPON"),
    (47, "OC", "AUS-INDONESIA IN $2.5M PACT"),
    (48, "OC", "AUSTRALIA SEEKS INTERPOL SEAT"),
    (49, "OC", "ASIO WARNS OF THREAT TO JEWS"),
    (50, "AS", "CHINA VISA-FREE FOR 49 NATIONS"),
]

TALLY = [("Europe", 7), ("Middle East", 5), ("Asia", 5), ("Americas", 12),
         ("Africa", 10), ("Oceania", 4), ("Global", 7)]

# Timeline: (hour 0-24, label, above_line?)
TIMELINE = [
    (3.3, "03:18  PAPUA TOLL 10", False),
    (6.33, "06:20  DENMARK NUCLEAR PACT", True),
    (8.07, "08:04  AUSTRALIA INTERPOL BID", False),
    (10.5, "10:30  BITCOIN DOWN 10%", True),
    (15.0, "15:00  HUANG FACES SENATE", False),
    (19.0, "EVENING  SENATE PASSES EPSTEIN BILL", True),
]

# Map markers: (story num, lon, lat) -- nudged so no two markers overlap.
MARKERS = [
    (1, 56.0, 26.0), (2, 30.5, 50.4), (3, -77.0, 38.9), (4, -86.0, 28.0),
    (5, 35.0, 31.5), (6, 2.35, 48.85), (7, 10.75, 59.9), (8, 84.0, 28.0),
    (9, 138.0, -4.5), (10, 116.4, 39.9), (11, -68.0, 44.0), (12, -72.3, 18.5),
    (13, -16.0, 20.0), (14, 3.4, 6.5), (15, 151.2, -33.9), (16, 16.0, 42.0),
]

# Rough continent outlines in (lon, lat), drawn from memory, stylised.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-165, 60)],
    # Greenland
    [(-55, 60), (-40, 70), (-30, 76), (-20, 70), (-45, 60)],
    # South America
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-70, -20), (-80, -5)],
    # Europe
    [(-10, 36), (-9, 43), (0, 46), (-2, 49), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (28, 60), (30, 70), (40, 68), (45, 60), (40, 55),
     (30, 50), (28, 45), (23, 40), (18, 40), (12, 44), (8, 44), (3, 43),
     (-2, 37)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -18), (32, -26),
     (26, -33), (20, -35), (15, -27), (12, -18), (9, -1), (4, 6),
     (-8, 4), (-13, 8)],
    # Asia
    [(30, 70), (45, 68), (60, 70), (70, 72), (90, 75), (110, 77), (130, 72),
     (150, 70), (170, 67), (178, 65), (170, 60), (162, 56), (158, 52),
     (142, 50), (140, 40), (130, 35), (127, 33), (122, 30), (120, 25),
     (110, 20), (105, 10), (100, 8), (98, 15), (92, 20), (88, 22),
     (80, 15), (75, 8), (72, 20), (66, 25), (60, 25), (56, 26), (52, 28),
     (48, 30), (43, 35), (40, 40), (35, 42), (30, 45), (28, 50), (30, 60)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -32), (153, -27), (146, -19),
     (142, -11), (137, -12), (132, -11), (130, -13), (126, -14),
     (122, -17), (118, -20)],
    # New Zealand
    [(167, -45), (174, -41), (178, -38), (175, -35), (173, -35), (167, -40)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51)],
]

# ---------------------------------------------------------------- helpers
def wrap(text, font, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def text_w(font, s):
    return font.getlength(s)

def is_dark(px):
    return sum(px[:3]) < 420

# ---------------------------------------------------------------- drawn scenes
def draw_star(d, cx, cy, r_out, r_in, n=8, fill=(255, 140, 0)):
    import math
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)

def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 240))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(38, 74, 110))
    # waves
    for i in range(5):
        wx = x + 8 + i * 46
        d.arc([wx, y + h - 16, wx + 34, y + h - 2], 0, 180, fill=(255, 255, 255), width=2)
    # mine, left of the ship
    mx, my = x + 26, y + h - 22
    for k in range(8):
        import math
        a = math.pi * k / 4
        d.line([mx + 7 * math.cos(a), my + 7 * math.sin(a),
                mx + 13 * math.cos(a), my + 13 * math.sin(a)], fill=INK, width=2)
    d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=INK)
    # tanker hull + containers
    hx, hy = x + 62, y + h - 34
    d.polygon([(hx, hy), (hx + 150, hy), (hx + 140, hy + 20), (hx + 8, hy + 20)],
              fill=(30, 30, 30))
    d.rectangle([hx + 18, hy - 14, hx + 58, hy], fill=(166, 25, 46))
    d.rectangle([hx + 62, hy - 14, hx + 102, hy], fill=(20, 52, 95))
    d.rectangle([hx + 106, hy - 14, hx + 138, hy], fill=(120, 120, 120))
    d.rectangle([hx + 118, hy - 30, hx + 134, hy - 14], fill=(240, 240, 240))
    d.line([hx + 126, hy - 42, hx + 126, hy - 30], fill=INK, width=2)
    # explosion above the hull
    draw_star(d, hx + 88, y + 26, 22, 9, n=9, fill=(255, 140, 0))
    draw_star(d, hx + 88, y + 26, 12, 5, n=9, fill=(255, 210, 0))

def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 226, 222))
    # smoke
    for cx, cy, r in [(x + 60, y + 13, 9), (x + 84, y + 12, 10), (x + 110, y + 13, 8)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 150, 150))
    # mall building, damaged roof: roof band y+22..y+36, body y+36..y+60
    bx, by = x + 30, y + 22
    d.polygon([(bx, by + 6), (bx + 40, by), (bx + 90, by + 4), (bx + 150, by),
               (bx + 178, by + 8), (bx + 178, by + 14), (bx, by + 14)],
              fill=(150, 40, 40))
    d.rectangle([bx, by + 14, bx + 178, y + h - 6], fill=(200, 196, 188))
    for row in range(2):
        for col in range(6):
            wx = bx + 12 + col * 28
            wy = by + 20 + row * 10
            d.rectangle([wx, wy, wx + 18, wy + 6], fill=(90, 110, 130))
    # flame on the roof
    draw_star(d, bx + 120, by + 2, 10, 4, n=7, fill=(255, 120, 0))

def scene_capitol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 232, 238))
    cx = x + w // 2
    # flag
    d.line([cx, y + 4, cx, y + 18], fill=INK, width=2)
    d.polygon([(cx, y + 4), (cx + 16, y + 8), (cx, y + 12)], fill=RED)
    # dome
    d.pieslice([cx - 34, y + 12, cx + 34, y + 52], 180, 360, fill=(240, 240, 235),
               outline=INK, width=2)
    d.rectangle([cx - 38, y + 46, cx + 38, y + 52], fill=(240, 240, 235), outline=INK)
    # drum + columns
    d.rectangle([cx - 46, y + 52, cx + 46, y + h - 12], fill=(245, 245, 240),
                outline=INK)
    for i in range(5):
        colx = cx - 38 + i * 19
        d.line([colx, y + 54, colx, y + h - 14], fill=INK, width=2)
    d.rectangle([cx - 52, y + h - 12, cx + 52, y + h - 6], fill=(200, 200, 195))

def scene_crypto(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 34, 56))
    # circuit lines
    for lx, ly in [(x + 12, y + 12), (x + 12, y + 52), (x + w - 40, y + 12)]:
        d.line([lx, ly, lx + 26, ly], fill=(90, 180, 120), width=2)
        d.ellipse([lx + 24, ly - 3, lx + 30, ly + 3], fill=(90, 180, 120))
    # padlock
    px, py = x + w // 2 - 26, y + 16
    d.arc([px + 10, py, px + 42, py + 26], 180, 360, fill=(255, 200, 60), width=4)
    d.rounded_rectangle([px, py + 18, px + 52, py + 48], 5, fill=(255, 200, 60))
    d.ellipse([px + 22, py + 28, px + 30, py + 36], fill=INK)
    d.line([px + 26, py + 34, px + 26, py + 42], fill=INK, width=3)
    # red down arrow
    ax, ay = x + w - 52, y + h - 26
    d.line([ax, ay - 14, ax, ay + 8], fill=(255, 70, 70), width=4)
    d.polygon([(ax - 8, ay + 2), (ax + 8, ay + 2), (ax, ay + 14)], fill=(255, 70, 70))
    f = F(SANS_B, 13)
    d.text((x + 12, y + h - 22), "BTC -14%", font=f, fill=(255, 120, 120))

SCENES = {1: scene_tanker, 2: scene_kyiv, 3: scene_capitol, 4: scene_crypto}

# ---------------------------------------------------------------- small icons (26x26)
def draw_icon(d, x, y, key):
    c = x + 13
    if key == "ballot":  # star of david-ish: two triangles
        d.polygon([(c, y + 2), (c + 9, y + 18), (c - 9, y + 18)], outline=NAVY, width=2)
        d.polygon([(c, y + 24), (c + 9, y + 8), (c - 9, y + 8)], outline=NAVY, width=2)
    elif key == "atom":
        d.ellipse([c - 3, y + 10, c + 3, y + 16], fill=RED)
        for a in (0, 60, 120):
            import math
            pts = []
            for t in range(0, 360, 12):
                r = math.radians(t)
                pts.append((c + 10 * math.cos(r) * math.cos(math.radians(a))
                            - 4 * math.sin(r) * math.sin(math.radians(a)),
                            y + 13 + 10 * math.cos(r) * math.sin(math.radians(a))
                            + 4 * math.sin(r) * math.cos(math.radians(a))))
            d.line(pts, fill=NAVY, width=1)
    elif key == "medal":
        d.ellipse([c - 8, y + 8, c + 8, y + 24], outline=NAVY, width=2)
        d.text((c - 3, y + 11), "N", font=F(SANS_B, 10), fill=NAVY)
        d.line([c - 6, y + 8, c - 10, y + 2], fill=RED, width=2)
        d.line([c + 6, y + 8, c + 10, y + 2], fill=RED, width=2)
    elif key == "flood":  # mountain + wave
        d.polygon([(x + 2, y + 16), (x + 10, y + 4), (x + 18, y + 16)], fill=NAVY)
        d.polygon([(x + 10, y + 16), (x + 18, y + 8), (x + 24, y + 16)], fill=GREY)
        for wy in (y + 19, y + 23):
            d.arc([x + 2, wy, x + 24, wy + 6], 0, 180, fill=(40, 110, 170), width=2)
    elif key == "megaphone":
        d.polygon([(x + 4, y + 10), (x + 20, y + 4), (x + 20, y + 22), (x + 4, y + 16)],
                  fill=RED)
        d.rectangle([x + 2, y + 12, x + 5, y + 18], fill=INK)
        d.line([x + 8, y + 18, x + 8, y + 24], fill=INK, width=2)
    elif key == "flags":
        d.line([x + 5, y + 3, x + 5, y + 24], fill=INK, width=2)
        d.polygon([(x + 5, y + 3), (x + 14, y + 6), (x + 5, y + 9)], fill=RED)
        d.line([x + 21, y + 3, x + 21, y + 24], fill=INK, width=2)
        d.polygon([(x + 21, y + 3), (x + 12, y + 6), (x + 21, y + 9)], fill=NAVY)
    elif key == "chip":
        d.rectangle([x + 6, y + 6, x + 20, y + 20], outline=INK, width=2)
        d.rectangle([x + 10, y + 10, x + 16, y + 16], fill=NAVY)
        for i in range(3):
            d.line([x + 9 + i * 4, y + 2, x + 9 + i * 4, y + 6], fill=INK, width=2)
            d.line([x + 9 + i * 4, y + 20, x + 9 + i * 4, y + 24], fill=INK, width=2)
            d.line([x + 2, y + 9 + i * 4, x + 6, y + 9 + i * 4], fill=INK, width=2)
            d.line([x + 20, y + 9 + i * 4, x + 24, y + 9 + i * 4], fill=INK, width=2)
    elif key == "helmet":
        d.pieslice([x + 3, y + 5, x + 23, y + 21], 180, 360, fill=NAVY)
        d.rectangle([x + 1, y + 19, x + 25, y + 22], fill=NAVY)
        d.text((c - 3, y + 8), "*", font=F(SANS_B, 10), fill=(255, 255, 255))
    elif key == "boat":
        d.polygon([(x + 3, y + 14), (x + 23, y + 14), (x + 19, y + 20), (x + 7, y + 20)],
                  fill=(120, 60, 20))
        d.line([x + 13, y + 14, x + 13, y + 4], fill=INK, width=2)
        d.polygon([(x + 13, y + 4), (x + 21, y + 12), (x + 13, y + 12)], fill=RED)
        d.arc([x + 2, y + 21, x + 24, y + 25], 0, 180, fill=(40, 110, 170), width=2)
    elif key == "ball":
        d.ellipse([x + 3, y + 3, x + 23, y + 23], outline=INK, width=2)
        d.polygon([(c, y + 8), (c + 5, y + 12), (c + 3, y + 18), (c - 3, y + 18),
                   (c - 5, y + 12)], fill=INK)
        for a, b in [((c, y + 8), (c, y + 3)), ((c + 5, y + 12), (x + 22, y + 10)),
                     ((c + 3, y + 18), (x + 18, y + 23)),
                     ((c - 3, y + 18), (x + 8, y + 23)),
                     ((c - 5, y + 12), (x + 4, y + 10))]:
            d.line([a, b], fill=INK, width=1)
    elif key == "sun":
        d.ellipse([c - 6, y + 7, c + 6, y + 19], fill=(255, 170, 0))
        for k in range(8):
            import math
            a = math.pi * k / 4
            d.line([c + 8 * math.cos(a), y + 13 + 8 * math.sin(a),
                    c + 12 * math.cos(a), y + 13 + 12 * math.sin(a)],
                   fill=(255, 140, 0), width=2)
    elif key == "globe":
        d.ellipse([x + 3, y + 3, x + 23, y + 23], outline=NAVY, width=2)
        d.arc([x + 3, y + 3, x + 23, y + 23], 200, 340, fill=NAVY, width=1)
        d.line([x + 3, y + 13, x + 23, y + 13], fill=NAVY, width=1)
        d.line([c, y + 3, c, y + 23], fill=NAVY, width=1)

# ---------------------------------------------------------------- layout
OL_FONT_SIZE = 12
OL_PITCH = 16
OL_COLS = [M, 512]
OL_COL_W = 476
OL_ROWS_Y0 = 730

def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    f_title = F(SERIF_B, 44)
    d.text((M, 18), "THE WORLD IN ONE DAY", font=f_title, fill=INK)
    f_date = F(SANS_B, 16)
    for i, s in enumerate(["THURSDAY", "3 DECEMBER 2026"]):
        tw = text_w(f_date, s)
        d.text((W - M - tw, 24 + i * 22), s, font=f_date, fill=RED if i == 0 else INK)
    f_tag = F(SANS_B, 13)
    d.text((M, 74), "50 DATED STORIES  \u2022  7 REGIONS  \u2022  16 DRAWN SCENES  "
                    "\u2022  NUMBERED MAP  \u2022  UTC TIMELINE",
           font=f_tag, fill=NAVY)
    d.line([(M, 94), (W - M, 94)], fill=INK, width=2)
    d.line([(M, 98), (W - M, 98)], fill=INK, width=1)

    # ---- heroes: 4 columns
    col_w, gap = 238, 8
    f_region = F(SANS_B, 11)
    f_head = F(SERIF_B, 14)
    f_body = F(SANS, 11)
    f_src = F(SANS_B, 9)
    for i, (num, region, head, body, src) in enumerate(HEROES):
        x = M + i * (col_w + gap)
        d.rectangle([x, 106, x + 20, 126], fill=RED)
        f_num = F(SANS_B, 13)
        nw = text_w(f_num, str(num))
        d.text((x + (20 - nw) / 2, 107), str(num), font=f_num, fill=(255, 255, 255))
        d.text((x + 26, 109), region, font=f_region, fill=RED)
        SCENES[num](d, x, 128, col_w, 66)
        d.rectangle([x, 128, x + col_w - 1, 128 + 66 - 1], outline=RULE, width=1)
        hl = wrap(head, f_head, col_w)
        assert len(hl) <= 2, f"hero {num} headline wraps to {len(hl)} lines"
        for j, ln in enumerate(hl):
            d.text((x, 198 + j * 16), ln, font=f_head, fill=INK)
        bl = wrap(body, f_body, col_w)
        assert len(bl) <= 4, f"hero {num} body wraps to {len(bl)} lines: {bl}"
        for j, ln in enumerate(bl):
            d.text((x, 230 + j * 13), ln, font=f_body, fill=INK)
        d.text((x, 284), "SOURCE: " + src, font=f_src, fill=GREY)
    d.line([(M, 300), (W - M, 300)], fill=RULE, width=1)

    # ---- map (left) + by the numbers (right)
    map_x0, map_y0, map_x1, map_y1 = M, 308, 660, 458
    d.rectangle([map_x0, map_y0, map_x1, map_y1], outline=INK, width=1)
    d.rectangle([map_x0 + 1, map_y0 + 1, map_x1 - 1, map_y1 - 1], fill=SEA)
    f_cap = F(SANS_B, 11)
    d.text((map_x0 + 8, map_y0 + 5),
           "THE DAY ON THE MAP \u2014 16 PLACES, NUMBERED", font=f_cap, fill=NAVY)
    px0, py0, px1, py1 = map_x0 + 6, map_y0 + 24, map_x1 - 6, map_y1 - 6

    def project(lon, lat):
        x = px0 + (lon + 170) / 360.0 * (px1 - px0)
        y = py0 + (75 - lat) / 130.0 * (py1 - py0)
        return x, y

    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    f_mk = F(SANS_B, 9)
    for num, lon, lat in MARKERS:
        cx, cy = project(lon, lat)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=(255, 255, 255))
        s = str(num)
        tw = text_w(f_mk, s)
        d.text((cx - tw / 2, cy - 6), s, font=f_mk, fill=(255, 255, 255))

    st_x0, st_x1 = 668, W - M
    d.rectangle([st_x0, map_y0, st_x1, map_y1], outline=INK, width=1)
    d.text((st_x0 + 10, map_y0 + 5), "BY THE NUMBERS", font=f_cap, fill=NAVY)
    f_tal = F(SANS, 11)
    f_talb = F(SANS_B, 11)
    ty = map_y0 + 22
    for region, count in TALLY:
        d.text((st_x0 + 10, ty), region, font=f_tal, fill=INK)
        cs = str(count)
        d.text((st_x1 - 10 - text_w(f_talb, cs), ty), cs, font=f_talb, fill=INK)
        ty += 12
    d.line([(st_x0 + 10, ty + 2), (st_x1 - 10, ty + 2)], fill=RULE, width=1)
    d.text((st_x0 + 10, ty + 6), "TOTAL", font=f_talb, fill=INK)
    d.text((st_x1 - 10 - text_w(f_talb, "50"), ty + 6), "50", font=f_talb, fill=RED)
    f_note = F(SANS, 9)
    note = wrap("DATE CHECK: every story happened on, or was first reported on, "
                "3 December 2026.", f_note, st_x1 - st_x0 - 20)
    ny = ty + 22
    assert ny + len(note) * 10 <= map_y1, "date-check note overflows stats box"
    for ln in note:
        d.text((st_x0 + 10, ny), ln, font=f_note, fill=GREY)
        ny += 10

    # ---- UTC timeline
    f_tl = F(SANS_B, 10)
    d.text((M, 466), "UTC", font=f_tl, fill=RED)
    line_y = 488
    d.line([(M, line_y), (W - M, line_y)], fill=INK, width=2)
    for hour, label, above in TIMELINE:
        tx = M + hour / 24.0 * CW
        d.line([(tx, line_y - 5), (tx, line_y + 5)], fill=RED, width=2)
        tw = text_w(f_tl, label)
        ly = 468 if above else 494
        d.text((tx - tw / 2, ly), label, font=f_tl, fill=INK)

    # ---- small stories: 12, two columns x six rows
    f_sec = F(SANS_B, 12)
    d.text((M, 512), "THE DAY IN BRIEF \u2014 12 MORE STORIES, EACH DATED 3 DECEMBER",
           font=f_sec, fill=NAVY)
    d.line([(M, 528), (W - M, 528)], fill=INK, width=1)
    f_sh = F(SANS_B, 12)
    f_ss = F(SANS, 10)
    f_snum = F(SANS_B, 11)
    small_col_w = (CW - 16) // 2
    for i, (num, region, head, summ, src, icon) in enumerate(SMALL):
        col = i % 2
        row = i // 2
        x = M + col * (small_col_w + 16)
        y = 534 + row * 30
        draw_icon(d, x, y, icon)
        tx = x + 32
        d.text((tx, y), f"{num}. {head}", font=f_sh, fill=INK)
        assert text_w(f_sh, f"{num}. {head}") <= small_col_w - 32, \
            f"small {num} headline too wide"
        d.text((tx, y + 14), f"{summ}  ({src})", font=f_ss, fill=GREY)
        assert text_w(f_ss, f"{summ}  ({src})") <= small_col_w - 32, \
            f"small {num} summary too wide"

    # ---- one-liners: 34, two columns x seventeen rows
    d.text((M, 712), "IN BRIEF \u2014 34 MORE, ONE LINE EACH", font=f_sec, fill=NAVY)
    d.line([(M, 728), (W - M, 728)], fill=INK, width=1)
    f_ol = F(SANS_B, OL_FONT_SIZE)
    f_olnum = F(SANS_B, OL_FONT_SIZE)
    f_olreg = F(SANS_B, OL_FONT_SIZE)
    for i, (num, code, text) in enumerate(ONELINERS):
        col = i % 2
        row = i // 2
        x = OL_COLS[col]
        y = OL_ROWS_Y0 + row * OL_PITCH
        d.text((x, y), f"{num:>2}", font=f_olnum, fill=RED)
        d.text((x + 28, y), code, font=f_olreg, fill=GREY)
        d.text((x + 60, y), text, font=f_ol, fill=INK)

    # ---- footer
    f_ft = F(SANS, 9)
    f_ft2 = F(SANS, 8)
    foot = ("Sources: Reuters, BBC, AP, AFP, Al Jazeera, UN News, CAF, Kyodo, "
            "SMH, Investopedia, Newsquawk, NNN, Spotify. Every story happened on, "
            "or was first reported on, 3 December 2026.")
    fw = text_w(f_ft, foot)
    d.text(((W - fw) / 2, 1004), foot, font=f_ft, fill=GREY)
    foot2 = "Rendered deterministically  \u2022  1024 x 1024  \u2022  entry for make.fun news-image-20261203"
    fw2 = text_w(f_ft2, foot2)
    d.text(((W - fw2) / 2, 1014), foot2, font=f_ft2, fill=GREY)
    return img

# ---------------------------------------------------------------- checks
def check_oneliners():
    """Every one-liner must fit its column on exactly one line."""
    f = F(SANS_B, OL_FONT_SIZE)
    worst = 0.0
    for num, code, text in ONELINERS:
        w = text_w(f, f"{num:>2}") + 28 + text_w(f, code) + 32 + text_w(f, text)
        # positions used in render: num at x, code at x+28, text at x+60
        w = 60 + text_w(f, text)
        worst = max(worst, w)
        assert w <= OL_COL_W - 8, f"one-liner {num} too wide: {w:.1f}px"
    return worst

def gap_row_ink_scan(img):
    """No-overlap proof for one-liners: for every pair of adjacent rows in
    each column, the lowest ink pixel of the upper row must sit strictly
    above the highest ink pixel of the row below (descenders of J/Q/comma
    are legitimate glyph parts, not overlap -- they end well above the
    next row's cap top). Returns (min_gap_px, bad_pairs)."""
    g = img.convert("L")
    min_gap = 999
    bad = []
    for col_x in OL_COLS:
        boxes = []
        for row in range(17):
            y_top = OL_ROWS_Y0 + row * OL_PITCH
            ys = []
            for yy in range(y_top, y_top + OL_PITCH):
                for xx in range(col_x, col_x + OL_COL_W):
                    if g.getpixel((xx, yy)) < 200:
                        ys.append(yy)
                        break
            boxes.append((min(ys), max(ys)) if ys else (None, None))
        for i in range(16):
            lo_i, hi_i = boxes[i]
            lo_j, _ = boxes[i + 1]
            gap = lo_j - hi_i - 1
            min_gap = min(min_gap, gap)
            if gap < 1:
                bad.append((col_x, i, gap))
    return min_gap, bad

def main():
    worst = check_oneliners()
    img = render()
    min_gap, bad = gap_row_ink_scan(img)
    assert not bad, f"one-liner rows overlap: {bad}"
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    data = buf.getvalue()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(out_dir, "entry.png")
    with open(out, "wb") as fh:
        fh.write(data)
    sha = hashlib.sha256(data).hexdigest()
    # determinism: render a second time, must be byte-identical
    img2 = render()
    buf2 = io.BytesIO()
    img2.save(buf2, format="PNG")
    sha2 = hashlib.sha256(buf2.getvalue()).hexdigest()
    assert sha == sha2, f"non-deterministic render: {sha} != {sha2}"
    print(f"entry.png  {len(data)} bytes  sha256 {sha}")
    print(f"one-liner max width {worst:.1f}px of {OL_COL_W - 8}px allowed")
    print(f"gap-row scan: min separation between adjacent one-liner rows "
          f"= {min_gap}px (34 rows x 2 cols, no overlap)")
    print(f"determinism: 2 renders identical ({sha[:12]}...)")
    print("stories: 4 heroes + 12 brief + 34 one-liners = 50; regions: 7")
    return 0

if __name__ == "__main__":
    sys.exit(main())
