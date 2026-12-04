#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news front page (1024x1024 PNG).

Local build tool only: renders entry.png with Pillow. The submitted
main.py is a separate stdlib-only copy program; the grading sandbox
has no Pillow, so this file is NOT the entrypoint.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 16                      # side margin
CW = W - 2 * M              # 992 content width
PAPER = (253, 253, 248)
INK = (17, 17, 17)
RED = (192, 57, 43)
GRAY = (110, 110, 105)
LINE = (200, 200, 192)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, font, max_w, draw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


WARNINGS = []


def fit_lines(text, font, max_w, draw, max_lines):
    """Wrap text; if it overflows max_lines, drop trailing words with ..."""
    lines = wrap(text, font, max_w, draw)
    if len(lines) <= max_lines:
        return lines
    WARNINGS.append("TRUNCATED: %r -> %d lines, max %d" % (text, len(lines), max_lines))
    out = lines[:max_lines]
    while out and draw.textlength(out[-1] + " ...", font=font) > max_w:
        out[-1] = out[-1].rsplit(" ", 1)[0] if " " in out[-1] else ""
    out[-1] = (out[-1] + " ...").strip()
    return out


CRED_COLOR = {"OFFICIAL": (27, 94, 32), "CONFIRMED": (21, 101, 192),
              "REPORTED": (194, 106, 0), "CLAIM": (183, 28, 28)}

STORIES = [
    dict(n=1, color=(31, 78, 121), region="USA", cred="CONFIRMED",
         scene="pardon", source="AP",
         title="Trump signs 63 pardons and commutations",
         summ="Drug and Clean Air Act cases lead the list; his second-term total now tops his first.",
         why="The biggest clemency burst since Clinton."),
    dict(n=2, color=(176, 48, 48), region="EUROPE", cred="CONFIRMED",
         scene="mall", source="Reuters",
         title="Russian strike on Kyiv mall kills four",
         summ="A missile hits a shopping mall after two days of heavy attacks on the capital.",
         why="Strikes now reach Kyiv's civilian heart."),
    dict(n=3, color=(122, 92, 0), region="EUROPE", cred="REPORTED",
         scene="flags", source="WSJ via Reuters",
         title="Rubio tells NATO Putin is not serious on peace",
         summ="Rubio warns the war risks spreading as Poland seeks missile shootdowns over Ukraine.",
         why="A split opens between Washington and Kyiv's hopes."),
    dict(n=4, color=(0, 77, 122), region="AFRICA", cred="CONFIRMED",
         scene="ship", source="Zelenskyy via Reuters",
         title="Ukraine sinks Russian corvette off Libya",
         summ="Sea drones hit the Mercury in Benghazi and damage the cargo ship MV Angara.",
         why="The war at sea now reaches the Mediterranean."),
    dict(n=5, color=(46, 125, 50), region="ASIA", cred="CONFIRMED",
         scene="train", source="Reuters",
         title="Kim heads home after landmark China visit",
         summ="Kim's first state visit to China ends with a pledge of closer cooperation.",
         why="A tighter Beijing-Pyongyang axis reshapes Asia."),
    dict(n=6, color=(106, 27, 154), region="USA", cred="CONFIRMED",
         scene="gavel", source="Al Jazeera / AFP",
         title="Bolton faces sentencing; US seeks five years",
         summ="The ex-adviser pleads guilty over classified files; his lawyers ask for probation.",
         why="A Trump critic may go to prison on Friday."),
    dict(n=7, color=(194, 106, 0), region="TECH", cred="CONFIRMED",
         scene="coin", source="AP / CNBC",
         title="Bitcoin plunges 12% on quantum warning",
         summ="US agencies warn AI threatens encryption; Bitcoin falls to its lowest since mid-2024.",
         why="Crypto's worst day in years shakes markets."),
    dict(n=8, color=(21, 101, 192), region="ASIA", cred="CONFIRMED",
         scene="parliament", source="Reuters",
         title="India approves bills to expand legislatures",
         summ="The upper house clears the electoral overhaul to redraw constituencies.",
         why="The biggest democracy rewrites its own map."),
    dict(n=9, color=(191, 54, 12), region="CLIMATE", cred="OFFICIAL",
         scene="sun", source="WMO",
         title="Record El Nino to persist into 2027",
         summ="Strongest on record since 1950; Pacific seas 3.6C above normal into February.",
         why="Extreme weather risk runs well into next year."),
    dict(n=10, color=(74, 20, 140), region="MIDDLE EAST", cred="REPORTED",
         scene="rocket", source="Al Jazeera",
         title="Saudi vows firm response to Houthi attacks",
         summ="Riyadh urges the UN to label the militia 'terrorist' after fresh attacks.",
         why="Gulf tensions rise again over the Red Sea."),
    dict(n=11, color=(27, 94, 32), region="SPORT", cred="OFFICIAL",
         scene="chess", source="The Hindu",
         title="Chess Game 8 drawn; Sindarov leads 5-3",
         summ="Gukesh still seeks a first win as the world title match reaches its final six games.",
         why="The champion is running out of time in Geneva."),
    dict(n=12, color=(0, 131, 143), region="ASIA", cred="OFFICIAL",
         scene="flood", source="Al Jazeera",
         title="Nepal declares 3,915 flood missing dead",
         summ="The August flash floods' toll jumps; 213 of the dead are Indian nationals.",
         why="One of Nepal's worst disasters is now counted."),
    dict(n=13, color=(55, 71, 79), region="USA", cred="REPORTED",
         scene="money", source="Times of India",
         title="Trump seeks a $1.5 trillion military budget",
         summ="The plan aims to match China's might; a key Senate vote tests the Saudi nuclear deal.",
         why="The biggest US defence ask in years."),
]

# (number, text, source, credibility)
ONE_LINERS = [
    (14, "France logs hottest year on record in 2026", "Meteo-France", "OFFICIAL"),
    (15, "Russia launches Starlink-rival satellites", "Reuters", "REPORTED"),
    (16, "Trump: Nobel chair ouster shows prize 'political'", "Reuters", "REPORTED"),
    (17, "Hasina delays Dec 16 return home", "Mathrubhumi", "REPORTED"),
    (18, "Ukraine hits oil refinery in Tatarstan", "Inovatif", "REPORTED"),
    (19, "80 UK MPs demand urgent Gaza aid action", "Al Jazeera", "REPORTED"),
    (20, "China moves US scholar Min Zin to detention", "Reuters", "REPORTED"),
    (21, "UN seeks $2.8bn to fight hunger in Horn of Africa", "UN", "REPORTED"),
    (22, "Venezuela to join IMF Article IV by mid-2027", "Times of India", "REPORTED"),
    (23, "Hasan faces Dec 5 firing-squad execution", "Times of India", "REPORTED"),
    (24, "Ex-NASA contractor stole lunar rover wheel", "AP", "REPORTED"),
    (25, "Trumps light National Christmas Tree", "Times of India", "REPORTED"),
    (26, "Epstein expert disputes suicide finding", "BBC", "REPORTED"),
    (27, "Reuters: Epstein's Russia trips to recruit women", "Reuters", "REPORTED"),
    (28, "Eisenkot nears new Israel government role", "Japan Times", "REPORTED"),
    (29, "Huang faces ridicule over affair scandal", "Japan Times", "REPORTED"),
    (30, "ADB $350m education aid for Bangladesh", "JagranJosh", "REPORTED"),
    (31, "Sweden signals continued partnership with India", "JagranJosh", "REPORTED"),
    (32, "Nepal launches Kathmandu Valley Vision 2040", "JagranJosh", "REPORTED"),
    (33, "Gagan Narang confirmed next IOA president", "JagranJosh", "REPORTED"),
    (34, "Tanvi Sharma advances at Guwahati Masters", "JagranJosh", "REPORTED"),
    (35, "Indian women boxers reach World Cup finals", "JagranJosh", "REPORTED"),
    (36, "Atiqa Mir wins FIA Junior Rising Stars", "JagranJosh", "REPORTED"),
    (37, "CAT 2026 provisional answer key released", "JagranJosh", "REPORTED"),
    (38, "US unveils new school lunch guidelines", "Inovatif", "REPORTED"),
    (39, "EU reviews stricter visa rules for Russians", "Inovatif", "REPORTED"),
    (40, "Epstein estate in multi-million settlement", "Inovatif", "REPORTED"),
    (41, "Australia to face Fiji in U15 Oceania Cup semis", "FIBA", "OFFICIAL"),
    (42, "Dow 51,157, ends 7-day win streak; S&P 7,406", "AP", "REPORTED"),
    (43, "Gold $3,765, +2.3%; Bitcoin ~$52,100", "AP / CNBC", "REPORTED"),
]

STATS = [
    ("63", "pardons and commutations signed by Trump"),
    ("4", "killed in the Kyiv shopping-mall strike"),
    ("-12%", "Bitcoin's intraday plunge on Dec 3"),
    ("5-3", "Sindarov leads Gukesh after Game 8"),
    ("3,915", "Nepal flood missing declared dead"),
    ("$1.5T", "Trump's proposed military budget"),
]

TIMELINE = [
    ("00-06 UTC", "Trump signs 63 pardons; corvette sunk"),
    ("06-12 UTC", "India bills pass; El Nino tops news"),
    ("12-18 UTC", "Bolton sentencing due; Kyiv mall toll"),
    ("18-24 UTC", "Chess Game 8 drawn; Bitcoin at 2-year low"),
]

PLACES = [
    (1, "Washington, US", -77, 39), (2, "Kyiv, Ukraine", 30, 50),
    (3, "Brussels, Belgium", 4.4, 50.8), (4, "Benghazi, Libya", 20, 32),
    (5, "Beijing, China", 116, 40), (6, "Greenbelt, US", -76.9, 39),
    (7, "New York, US", -74, 40.7), (8, "New Delhi, India", 77.2, 28.6),
    (9, "Pacific Ocean", -140, 0), (10, "Riyadh, Saudi Arabia", 46.7, 24.6),
    (11, "Geneva, Switzerland", 6.1, 46.2), (12, "Kathmandu, Nepal", 85.3, 27.7),
    (13, "Washington, US", -77, 39),
]

# ---------- flat-vector scenes (PIL shapes only, no photos) ----------
def scene_pardon(d, x, y, w, h, c):
    d.rectangle([x + w * 0.22, y + 4, x + w * 0.78, y + h - 4], fill=(255, 255, 255),
                outline=c, width=2)
    for i in range(3):
        d.line([x + w * 0.30, y + 12 + i * 7, x + w * 0.70, y + 12 + i * 7],
               fill=c, width=2)
    d.ellipse([x + w * 0.38, y + h - 18, x + w * 0.62, y + h - 2], fill=RED)
    d.line([x + w * 0.80, y + h * 0.30, x + w * 0.95, y + h * 0.70], fill=c, width=3)


def scene_mall(d, x, y, w, h, c):
    d.rectangle([x + 6, y + h * 0.40, x + w - 6, y + h - 4], fill=c)
    for i in range(3):
        d.rectangle([x + 10 + i * (w - 20) / 3, y + h * 0.48,
                     x + 10 + (i + 1) * (w - 20) / 3 - 4, y + h * 0.62],
                    fill=PAPER)
    d.ellipse([x + w * 0.30, y + 2, x + w * 0.55, y + h * 0.30], fill=(90, 90, 90))
    d.ellipse([x + w * 0.50, y + 6, x + w * 0.75, y + h * 0.34], fill=(120, 120, 120))
    d.polygon([(x + w * 0.55, y + h * 0.30), (x + w * 0.75, y + h * 0.42),
               (x + w * 0.70, y + h * 0.42), (x + w * 0.60, y + h * 0.34)],
              fill=(255, 120, 40))


def scene_flags(d, x, y, w, h, c):
    d.rectangle([x + 4, y + 6, x + w * 0.48, y + h - 6], fill=(31, 78, 121))
    d.rectangle([x + w * 0.52, y + 6, x + w - 4, y + h - 6], fill=(176, 48, 48))
    for sx, col in ((x + w * 0.26, (255, 215, 0)), (x + w * 0.74, (255, 255, 255))):
        d.ellipse([sx - 3, y + h * 0.35, sx + 3, y + h * 0.35 + 6], fill=col)
        d.ellipse([sx - 3, y + h * 0.55, sx + 3, y + h * 0.55 + 6], fill=col)


def scene_ship(d, x, y, w, h, c):
    d.polygon([(x + 4, y + h * 0.45), (x + w - 4, y + h * 0.45),
               (x + w - 16, y + h - 12), (x + 16, y + h - 12)], fill=c)
    d.rectangle([x + w * 0.48, y + 4, x + w * 0.52, y + h * 0.45], fill=c)
    d.rectangle([x + w * 0.30, y + h * 0.28, x + w * 0.70, y + h * 0.45], fill=(90, 90, 90))
    for wy in (h - 8, h - 3):
        for wx in range(0, int(w), 14):
            d.arc([x + wx, y + wy - 3, x + wx + 12, y + wy + 3], 180, 360,
                  fill=(21, 101, 192), width=2)


def scene_train(d, x, y, w, h, c):
    d.rectangle([x + 6, y + 6, x + w - 6, y + h - 10], fill=c)
    d.rectangle([x + 12, y + 8, x + w * 0.45, y + h * 0.48], fill=PAPER)
    d.rectangle([x + w * 0.55, y + 8, x + w - 12, y + h * 0.48], fill=PAPER)
    for i in range(3):
        cx = x + w * (0.25 + i * 0.25)
        d.ellipse([cx - 5, y + h - 12, cx + 5, y + h - 2], fill=(40, 40, 40))
    d.line([x, y + h - 2, x + w, y + h - 2], fill=(90, 90, 90), width=2)


def scene_gavel(d, x, y, w, h, c):
    d.rectangle([x + w * 0.30, y + h * 0.28, x + w * 0.72, y + h * 0.52], fill=c)
    d.line([x + w * 0.50, y + h * 0.50, x + w * 0.78, y + h * 0.92], fill=c, width=4)
    d.rectangle([x + w * 0.18, y + h * 0.82, x + w * 0.86, y + h * 0.92],
                fill=(120, 90, 40))
    d.ellipse([x + w * 0.14, y + h * 0.10, x + w * 0.30, y + h * 0.26],
              outline=c, width=2)


def scene_coin(d, x, y, w, h, c):
    cx, cy, r = x + w * 0.34, y + h * 0.52, min(w, h) * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 193, 7), outline=c, width=2)
    d.text((cx, cy), "B", font=F(SANS_B, 16), fill=c, anchor="mm")
    pts = [(x + w * 0.62, y + h * 0.75), (x + w * 0.72, y + h * 0.45),
           (x + w * 0.82, y + h * 0.60), (x + w * 0.94, y + h * 0.25)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(x + w * 0.88, y + h * 0.25), (x + w * 0.96, y + h * 0.25),
               (x + w * 0.94, y + h * 0.33)], fill=RED)


def scene_parliament(d, x, y, w, h, c):
    d.rectangle([x + 4, y + h - 8, x + w - 4, y + h], fill=c)
    d.rectangle([x + w * 0.12, y + h * 0.42, x + w * 0.88, y + h - 8], fill=c)
    d.ellipse([x + w * 0.38, y + 2, x + w * 0.62, y + h * 0.42], fill=c)
    for i in range(5):
        cx = x + w * (0.18 + i * 0.16)
        d.rectangle([cx, y + h * 0.50, cx + 3, y + h - 8], fill=PAPER)


def scene_sun(d, x, y, w, h, c):
    cx, cy, r = x + w * 0.32, y + h * 0.38, min(w, h) * 0.26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 160, 0))
    for i in range(8):
        import math
        a = i * math.pi / 4
        d.line([cx + (r + 2) * math.cos(a), cy + (r + 2) * math.sin(a),
                cx + (r + 7) * math.cos(a), cy + (r + 7) * math.sin(a)],
               fill=(255, 160, 0), width=2)
    for wy in (h * 0.70, h * 0.82, h * 0.94):
        for wx in range(0, int(w), 14):
            d.arc([x + wx, y + wy - 3, x + wx + 12, y + wy + 3], 180, 360,
                  fill=(21, 101, 192), width=2)


def scene_rocket(d, x, y, w, h, c):
    d.polygon([(x + w * 0.5, y + 2), (x + w * 0.68, y + h * 0.30),
               (x + w * 0.32, y + h * 0.30)], fill=c)
    d.rectangle([x + w * 0.32, y + h * 0.30, x + w * 0.68, y + h * 0.68], fill=c)
    d.ellipse([x + w * 0.40, y + h * 0.38, x + w * 0.60, y + h * 0.58], fill=PAPER)
    d.polygon([(x + w * 0.32, y + h * 0.68), (x + w * 0.50, y + h * 0.68),
               (x + w * 0.42, y + h - 4)], fill=(255, 120, 40))
    d.polygon([(x + w * 0.68, y + h * 0.68), (x + w * 0.50, y + h * 0.68),
               (x + w * 0.58, y + h - 4)], fill=(255, 120, 40))


def scene_chess(d, x, y, w, h, c):
    s = min(w, h) - 8
    ox, oy = x + (w - s) / 2, y + (h - s) / 2
    cell = s / 4
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                d.rectangle([ox + col * cell, oy + r * cell,
                             ox + (col + 1) * cell, oy + (r + 1) * cell],
                            fill=(60, 60, 60))
    d.ellipse([ox + 0.5 * cell, oy + 0.5 * cell, ox + 1.5 * cell, oy + 1.5 * cell],
              fill=(255, 255, 255), outline=c, width=2)
    d.ellipse([ox + 2.5 * cell, oy + 2.5 * cell, ox + 3.5 * cell, oy + 3.5 * cell],
              fill=c)


def scene_flood(d, x, y, w, h, c):
    d.polygon([(x + w * 0.15, y + h * 0.45), (x + w * 0.5, y + 6),
               (x + w * 0.85, y + h * 0.45)], fill=c)
    d.rectangle([x + w * 0.20, y + h * 0.45, x + w * 0.80, y + h * 0.62], fill=c)
    for wy in (h * 0.70, h * 0.82, h * 0.94):
        for wx in range(0, int(w), 14):
            d.arc([x + wx, y + wy - 3, x + wx + 12, y + wy + 3], 180, 360,
                  fill=(21, 101, 192), width=2)


def scene_money(d, x, y, w, h, c):
    d.rectangle([x + 6, y + h * 0.25, x + w - 6, y + h * 0.75], fill=(27, 94, 32))
    d.ellipse([x + w * 0.38, y + h * 0.32, x + w * 0.62, y + h * 0.68],
              outline=(255, 215, 0), width=2)
    d.text((x + w * 0.5, y + h * 0.5), "$", font=F(SANS_B, 16),
           fill=(255, 215, 0), anchor="mm")
    d.rectangle([x + w * 0.70, y + 4, x + w - 4, y + h * 0.30], fill=(255, 215, 0))


SCENES = {"pardon": scene_pardon, "mall": scene_mall, "flags": scene_flags,
          "ship": scene_ship, "train": scene_train, "gavel": scene_gavel,
          "coin": scene_coin, "parliament": scene_parliament, "sun": scene_sun,
          "rocket": scene_rocket, "chess": scene_chess, "flood": scene_flood,
          "money": scene_money}


# ---------- story card ----------
def draw_card(d, x, y, w, h, s, big):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=LINE, width=1)
    d.rectangle([x, y, x + w, y + 5], fill=s["color"])
    scene_h = 36 if big else 30
    sy = y + 5
    d.rectangle([x, y + 5, x + w, sy + scene_h], fill=(244, 244, 238))
    d.rectangle([x + 5, sy + 4, x + 25, sy + 24], fill=s["color"])
    d.text((x + 15, sy + 14), str(s["n"]), font=F(SANS_B, 12), fill=(255, 255, 255),
           anchor="mm")
    SCENES[s["scene"]](d, x + w - 78, sy + 3, 72, scene_h - 6, s["color"])
    ty = sy + scene_h + 4
    tag_f = F(SANS_B, 10 if big else 9)
    d.text((x + 7, ty), s["region"], font=tag_f, fill=INK)
    cred = s["cred"]
    cw = d.textlength(cred, font=tag_f)
    d.rectangle([x + w - cw - 11, ty - 1, x + w - 5, ty + 11], fill=CRED_COLOR[cred])
    d.text((x + w - cw - 8, ty + 5), cred, font=tag_f, fill=(255, 255, 255), anchor="lm")
    ty += 13 if big else 12
    title_f = F(SANS_B, 15 if big else 12)
    title_lines = fit_lines(s["title"], title_f, w - 14, d, 2)
    for ln in title_lines:
        d.text((x + 7, ty), ln, font=title_f, fill=INK)
        ty += 16 if big else 13
    summ_f = F(SANS, 11 if big else 10)
    summ_lines = fit_lines(s["summ"], summ_f, w - 14, d, 2 if big else 3)
    for ln in summ_lines:
        d.text((x + 7, ty), ln, font=summ_f, fill=(40, 40, 40))
        ty += 12 if big else 11
    why_f = F(SANS, 10 if big else 9)
    why_prefix = "WHY IT MATTERS: " if big else "WHY: "
    why_lines = fit_lines(why_prefix + s["why"], why_f, w - 14, d, 2)
    for ln in why_lines:
        d.text((x + 7, ty), ln, font=why_f, fill=(90, 40, 40))
        ty += 11 if big else 10
    src_f = F(SANS, 9 if big else 8)
    d.text((x + 7, y + h - 11), "Source: " + s["source"], font=src_f, fill=GRAY)


# ---------- world map ----------
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 48),
     (-135, 58), (-155, 60), (-168, 66)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-75, -20),
     (-80, -5), (-80, 10)],
    [(-10, 36), (-9, 43), (0, 44), (3, 48), (8, 54), (12, 56), (18, 56),
     (24, 60), (30, 62), (32, 70), (40, 68), (45, 60), (40, 50), (35, 45),
     (28, 41), (22, 38), (18, 40), (12, 44), (8, 44), (3, 43), (-2, 37),
     (-10, 36)],
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (48, 11),
     (51, 2), (40, -10), (35, -18), (28, -26), (20, -35), (15, -28),
     (12, -18), (9, -1), (4, 6), (-8, 5), (-16, 12), (-17, 20), (-15, 28),
     (-10, 31), (-6, 35)],
    [(40, 68), (55, 72), (70, 73), (90, 75), (110, 76), (130, 72), (160, 70),
     (178, 66), (170, 60), (162, 55), (158, 50), (142, 45), (140, 40),
     (135, 35), (127, 35), (122, 30), (120, 25), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (80, 20), (75, 10), (72, 20), (65, 25),
     (58, 26), (52, 28), (48, 30), (42, 38), (40, 45), (40, 55), (40, 68)],
    [(114, -22), (124, -15), (132, -12), (142, -11), (150, -22), (153, -28),
     (150, -37), (140, -38), (130, -32), (124, -33), (115, -35), (114, -22)],
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 236, 242), outline=LINE, width=1)
    for poly in CONTINENTS:
        pts = [(x + (lon + 180) / 360 * w, y + (90 - lat) / 180 * h) for lon, lat in poly]
        d.polygon(pts, fill=(205, 205, 195), outline=(150, 150, 140))
    offs = {1: (0, 0), 6: (13, -9), 13: (-13, 10)}
    for n, name, lon, lat in PLACES:
        px = x + (lon + 180) / 360 * w
        py = y + (90 - lat) / 180 * h
        dx, dy = offs.get(n, (0, 0))
        px, py = px + dx, py + dy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px, py), str(n), font=F(SANS_B, 9), fill=(255, 255, 255), anchor="mm")


# ---------- page ----------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # top stats line
    stats_line = ("THE WORLD IN ONE DAY  \u00b7  43 STORIES  \u00b7  10 REGIONS  \u00b7  "
                  "14 FIELDS  \u00b7  ALL HAPPENED OR FIRST REPORTED ON FRI 4 DEC 2026")
    d.text((W / 2, 16), stats_line, font=F(SANS_B, 13), fill=INK, anchor="mm")
    d.line([M, 28, W - M, 28], fill=INK, width=2)

    # date title + lead
    d.text((W / 2, 60), "Friday 4 December 2026", font=F(SERIF_B, 52),
           fill=INK, anchor="mm")
    lead = ("Trump signs 63 pardons  \u00b7  Ukraine sinks Russian corvette  "
            "\u00b7  Bitcoin plunges")
    d.text((W / 2, 100), lead, font=F(SERIF, 19), fill=RED, anchor="mm")

    # six stat bars
    bx, by, bw, bh, gap = M, 122, 158, 62, 8.8
    bar_colors = [(31, 78, 121), (176, 48, 48), (194, 106, 0), (27, 94, 32),
                  (0, 131, 143), (55, 71, 79)]
    for i, (num, label) in enumerate(STATS):
        x = bx + i * (bw + gap)
        d.rectangle([x, by, x + bw, by + bh], fill=(255, 255, 255), outline=LINE, width=1)
        d.rectangle([x, by, x + bw, by + 3], fill=bar_colors[i])
        d.text((x + bw / 2, by + 20), num, font=F(SANS_B, 26), fill=INK, anchor="mm")
        lab_lines = fit_lines(label, F(SANS, 10), bw - 12, d, 2)
        ly = by + 38
        for ln in lab_lines:
            d.text((x + bw / 2, ly), ln, font=F(SANS, 10), fill=(60, 60, 60), anchor="ma")
            ly += 12

    # black UTC timeline strip
    ty, th = 192, 28
    d.rectangle([M, ty, W - M, ty + th], fill=INK)
    seg_w = CW / 4
    for i, (t, item) in enumerate(TIMELINE):
        x = M + i * seg_w + 8
        d.text((x, ty + 6), t, font=F(SANS_B, 10), fill=(255, 215, 0))
        it = item
        f = F(SANS, 10)
        while d.textlength(it, font=f) > seg_w - 16 and " " in it:
            it = it.rsplit(" ", 1)[0] + " ..."
        d.text((x, ty + 17), it, font=f, fill=(255, 255, 255))

    # story cards: 3 big, then 5 + 5 small
    cy, ch, cgap = 228, 150, 5
    big_w = (CW - 2 * 8) / 3
    for i in range(3):
        draw_card(d, M + i * (big_w + 8), cy, big_w, ch, STORIES[i], big=True)
    small_w = (CW - 4 * 6) / 5
    for r in range(2):
        for i in range(5):
            s = STORIES[3 + r * 5 + i]
            draw_card(d, M + i * (small_w + 6), cy + ch + cgap + r * (ch + cgap),
                      small_w, ch, s, big=False)

    # map section
    my = 694
    d.text((M, my), "WHERE IT HAPPENED", font=F(SANS_B, 14), fill=INK)
    d.text((M + 175, my + 1), "13 stories, 13 places - numbers match the cards",
           font=F(SANS, 11), fill=GRAY)
    draw_map(d, M, my + 20, 620, 88)
    lx = M + 620 + 14
    d.text((lx, my + 20), "PLACES", font=F(SANS_B, 10), fill=GRAY)
    leg_f = F(SANS, 10)
    for col in range(2):
        for row in range(7):
            idx = col * 7 + row
            if idx >= len(PLACES):
                break
            n, name, _, _ = PLACES[idx]
            yy = my + 36 + row * 12
            xx = lx + col * 178
            d.text((xx, yy), "%d  %s" % (n, name), font=leg_f, fill=INK)

    # ALSO ON section: 30 one-liners in 3 columns x 10 rows
    ay = 806
    d.text((M, ay), "ALSO ON FRIDAY 4 DECEMBER", font=F(SANS_B, 14), fill=INK)
    d.text((M + 270, ay + 1), "stories 14-43, one line each", font=F(SANS, 11), fill=GRAY)
    col_w = (CW - 2 * 8) / 3
    item_f = F(SANS, 9)
    cred_short = {"OFFICIAL": "OFF", "CONFIRMED": "CON", "REPORTED": "REP", "CLAIM": "CLM"}
    for col in range(3):
        for row in range(10):
            n, text, src, cred = ONE_LINERS[col * 10 + row]
            line = "%d. %s \u00b7 %s [%s]" % (n, text, src, cred_short[cred])
            if d.textlength(line, font=item_f) > col_w:
                WARNINGS.append("ONE-LINER TOO LONG: %r" % line)
            while d.textlength(line, font=item_f) > col_w and " " in text:
                text = text.rsplit(" ", 1)[0]
                line = "%d. %s... \u00b7 %s [%s]" % (n, text, src, cred_short[cred])
            d.text((M + col * (col_w + 8), ay + 22 + row * 13.8), line,
                   font=item_f, fill=(30, 30, 30))

    # DATE CHECK box
    dy = 968
    d.rectangle([M, dy, W - M, dy + 33], fill=(253, 240, 238),
                outline=RED, width=2)
    dc_f = F(SANS, 10)
    d.text((M + 8, dy + 5),
           "DATE CHECK \u2014 Every story above happened or was first reported on "
           "Friday 4 December 2026. Markets are Dec 3 closes, reported Dec 4.",
           font=F(SANS_B, 10), fill=(140, 20, 20))
    d.text((M + 8, dy + 19),
           "Excluded: Senate Epstein bill (3 Dec)  \u00b7  Xi-Kim summit (3 Dec)  "
           "\u00b7  Turkiye quake (3 Dec)  \u00b7  Spain election (29 Nov)  "
           "\u00b7  Hong Kong fire (3 Dec 2025).",
           font=dc_f, fill=(140, 20, 20))

    # footer
    fy = 1006
    foot = ("HOW SURE:  OFFICIAL official record  \u00b7  CONFIRMED 2+ outlets  "
            "\u00b7  REPORTED single outlet  \u00b7  CLAIM unverified    |    "
            "\u2248 approx.  \u00b7  all scenes drawn, not photos")
    d.text((W / 2, fy), foot, font=F(SANS, 9), fill=GRAY, anchor="ma")

    img.save("entry.png", format="PNG")
    print("saved entry.png", img.size,
          hashlib.sha256(open("entry.png", "rb").read()).hexdigest())
    if WARNINGS:
        print("WARNINGS (%d):" % len(WARNINGS))
        for w in WARNINGS:
            print("  " + w)
    else:
        print("no truncation warnings")


if __name__ == "__main__":
    main()
