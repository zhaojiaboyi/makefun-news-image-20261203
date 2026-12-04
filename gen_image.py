#!/usr/bin/env python3
"""Build-time renderer for make.fun news-image-20261203.

Draws one 1024x1024 image summing up Thursday 3 December 2026 (UTC):
43 dated stories across 10 regions -- 13 numbered cards with verification
badges, 30 one-line briefs, a numbers strip, a UTC timeline, a dot-grid
world map with numbered pins, and a DATE CHECK box listing prior-day items
that were deliberately left out.

This file runs only at build time (it needs Pillow). It writes entry.png
beside itself; the shipped entrypoint main.py is stdlib-only and copies
those committed bytes to the grader's output folder, because the grading
sandbox's pinned Python image has no Pillow.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# --------------------------------------------------------------------------
# Fonts (defensive: never raise)
# --------------------------------------------------------------------------

_BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
]
_REG_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
]

_font_cache = {}


def get_font(size, bold=False):
    """Return a font of roughly `size` px; never raises."""
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]
    font = None
    if os.environ.get("MAKEFUN_FORCE_NO_FONTS") != "1":
        for path in (_BOLD_PATHS if bold else _REG_PATHS):
            try:
                font = ImageFont.truetype(path, size)
                break
            except Exception:
                font = None
    if font is None:
        try:
            font = ImageFont.load_default(size=size)
        except Exception:
            font = ImageFont.load_default()
    _font_cache[key] = font
    return font


# --------------------------------------------------------------------------
# Colours
# --------------------------------------------------------------------------

INK = (24, 26, 32)
PAPER = (250, 248, 243)
RED = (178, 34, 52)
NAVY = (27, 58, 95)
GREY = (105, 108, 115)
CARD_BG = (255, 255, 255)
CARD_EDGE = (205, 200, 188)
AMBER = (255, 196, 0)
BADGE_COLORS = {
    "OFFICIAL": (27, 94, 48),
    "REPORTED": (154, 102, 10),
    "CLAIM": (178, 34, 52),
}

# --------------------------------------------------------------------------
# Story data (all 3 December 2026; research notes: news-20261203-notes.md)
# --------------------------------------------------------------------------

# (number, region, kicker, title, summary, badge, source, lon, lat)
CARDS = [
    (1, "EUROPE", "EUROPE - UKRAINE WAR",
     "Kyiv shopping centre hit, at least 4 killed",
     "Morning strike on the Obolon district mall; Mayor Klitschko confirmed the toll.",
     "OFFICIAL", "BBC / Reuters", 30.5, 50.4),
    (2, "MIDDLE EAST", "MIDDLE EAST - ENERGY",
     "Tanker explodes on sea mine leaving Hormuz",
     "Tanker caught fire striking a mine on the southern exit route; covert-exit account is Iran's.",
     "CLAIM", "Reuters (IRGC statement)", 56.5, 26.5),
    (3, "MIDDLE EAST", "MIDDLE EAST - GAZA",
     "Gaza stabilization force: 500 troops in 60 days",
     "First units could deploy to a Rafah base within 60 days, commander Jeffers briefed.",
     "OFFICIAL", "Reuters", 34.3, 31.3),
    (4, "MIDDLE EAST", "MIDDLE EAST - ISRAEL",
     "Eisenkot back on track as Bennett's partners defect",
     "Six faction partners broke with Bennett and said they would negotiate directly with Eisenkot.",
     "REPORTED", "Reuters", 35.2, 32.2),
    (5, "EUROPE", "EUROPE - DEFENCE",
     "Denmark and France to sign nuclear deterrence declaration",
     "PM Frederiksen meets Macron in Paris to sign a declaration of intent on nuclear cooperation.",
     "OFFICIAL", "Reuters", 2.3, 48.9),
    (6, "SOUTH ASIA", "SOUTH ASIA - INDIA",
     "India Rajya Sabha passes delimitation package 177-65",
     "Lok Sabha ceiling 550 to 850 with 33% women's reservation linked; state ratification still needed.",
     "OFFICIAL", "Hindu BusinessLine / ANI", 77.2, 28.6),
    (7, "EAST ASIA", "EAST ASIA - CHINA / JAPAN",
     "East China Sea patrols: China and Japan trade warnings",
     "Beijing cited combat-readiness patrols; Tokyo said it scrambled fighters and will stay alert.",
     "REPORTED", "Reuters", 124.0, 28.0),
    (8, "GLOBAL", "GLOBAL - CLIMATE",
     "WMO: this El Nino is the strongest since the 1950s",
     "Confirmed 3 Dec; expected to last to at least March 2027.",
     "OFFICIAL", "WMO / BBC", 6.1, 46.2),
    (9, "EUROPE", "EUROPE - UK",
     "UK plans to ban ransomware payments by public sector",
     "Hospitals, schools, councils, power and transport covered; reporting duties for larger firms. Not yet law.",
     "OFFICIAL", "GOV.UK / Reuters", -0.1, 51.5),
    (10, "LATIN AMERICA", "AMERICAS - VENEZUELA",
     "Gonzalez sets out from Madrid for Caracas",
     "At Madrid airport to fly home after more than two years in exile; arrival not yet confirmed.",
     "REPORTED", "Reuters", -3.7, 40.4),
    (11, "GLOBAL", "GLOBAL - SPACE",
     "Europa Clipper swings past Earth at 20:14 UTC",
     "Closest approach 3,140-3,450 km west of Africa; Jupiter orbit due April 2030.",
     "OFFICIAL", "NASA", -15.0, 5.0),
    (12, "GLOBAL", "GLOBAL - MARKETS",
     "Bitcoin falls about 14% intraday to near $51k",
     "Slide followed NSA/AI-encryption warnings; crypto market value under $2tn intraday.",
     "REPORTED", "Investopedia", -74.0, 40.7),
    (13, "NORTH AMERICA", "NORTH AMERICA - TECH",
     "Nvidia's Huang due to testify; shares down ~3%",
     "CEO Jensen Huang's public testimony due 3 Dec; stock lower premarket and intraday.",
     "REPORTED", "Investopedia", -122.0, 37.4),
]

# (region, text)
BRIEFS = [
    ("EUROPE", "Germany summoned Russia's ambassador over Kyiv embassy damage"),
    ("EUROPE", "Russia MoD said it struck two cargo vessels SW of Odesa (CLAIM)"),
    ("EUROPE", "Kharkiv strike injured nine, mayor confirmed"),
    ("EUROPE", "Nobel Peace Prize committee head Frydnes removed by Labour"),
    ("EUROPE", "Vatican review criticised Church handling of abuse survivors"),
    ("EUROPE", "EU ministers backed tighter limits on Russian travel visas"),
    ("EUROPE", "EU accused Meta of failing to protect users from scammers"),
    ("EUROPE", "UK services PMI 53.3 in November, nine-month high"),
    ("EUROPE", "German services PMI 55.1, strongest in over three years"),
    ("EUROPE", "UK/France/Germany advisers in Washington for Ukraine talks"),
    ("MIDDLE EAST", "Four Syrian officers killed in Houthi strike on Saudi base"),
    ("MIDDLE EAST", "Nvidia chips reportedly trained Iranian-owned satellite AI"),
    ("EAST ASIA", "Kim Jong Un wrapped up two-day state visit to China"),
    ("EAST ASIA", "China core AI industry passed 1.2tn yuan, MIIT said"),
    ("EAST ASIA", "South Korea to launch free AI services on Korean models Dec 15"),
    ("EAST ASIA", "Japan NPA: 10 more prefectures misused expired licence data"),
    ("SOUTH ASIA", "Accenture and Jio to put $240m each into AI enterprise JV"),
    ("SOUTH ASIA", "Premji Invest fifth fund: $1.5bn for AI, chips, robotics"),
    ("NORTH AMERICA", "Canada FM Anand: 'fatigue is not an option' on Ukraine"),
    ("NORTH AMERICA", "US initial jobless claims 181k, lowest since May 1969"),
    ("NORTH AMERICA", "US ISM Services 55.8 in November vs 54.5 expected"),
    ("NORTH AMERICA", "Salesforce shares down about 9% after earnings"),
    ("NORTH AMERICA", "Trump expected to sign environmental-overhaul bill"),
    ("CARIBBEAN", "Salvadoran troops secured power facility and coast guard HQ in Haiti"),
    ("AFRICA", "Nigeria Army promoted top generals incl. Boko Haram commanders"),
    ("AFRICA", "DR Congo: first Bundibugyo Ebola vaccine doses given in Ituri"),
    ("AFRICA", "Sudan: fewer than 70,000 people remain in El Fasher"),
    ("OCEANIA", "Australia: David Hore named next Victoria Cross recipient"),
    ("OCEANIA", "NZ commits over $20m as Pacific battles El Nino drought"),
    ("GLOBAL", "FAO: farm output +62% since 2000 while hunger persisted"),
]

NUMBERS = [
    ("4+", "killed in Kyiv\nmall strike"),
    ("177-65", "Rajya Sabha\ndelimitation vote"),
    ("500", "Gaza force troops\nwithin 60 days"),
    ("181k", "US jobless claims\nlowest since 1969"),
    ("-14%", "Bitcoin intraday\nto near $51k"),
    ("20:14", "UTC Europa Clipper\nclosest approach"),
]

TIMELINE = [
    ("06:20", "Denmark-France\nnuclear deal, Paris"),
    ("09:43", "UK ransomware-ban\nplan published"),
    ("16:31", "Gaza force briefing:\n500 in 60 days"),
    ("18:02", "Markets snapshot:\noil down, gold up"),
    ("19:37", "E3 advisers in\nWashington"),
    ("20:14", "Europa Clipper\nclosest approach"),
    ("20:17", "Salvadoran troops\nsecure Haiti sites"),
]

DATE_CHECK = [
    "Nepal flood death toll announced (2 Dec)",
    "Spotify Wrapped 2026 dropped (2 Dec)",
    "US Treasury action on UBL UAE branches (2 Dec)",
    "Zelenskyy air-defence appeal (2 Dec)",
    "Tech giants' joint encryption call (2 Dec)",
    "Epstein estate $35m settlement (2 Dec)",
    "Lucas County uncounted ballots (2 Dec)",
    "California AG Kalshi lawsuit (2 Dec)",
    "India Lok Sabha delimitation vote (1 Dec)",
]

# Coarse landmass boxes (lon0, lon1, lat0, lat1) for the dot-grid map.
LAND = [
    (-168, -140, 55, 72), (-140, -55, 42, 72), (-125, -66, 24, 49),
    (-117, -86, 14, 32), (-92, -77, 7, 18), (-58, -20, 60, 83),
    (-79, -60, -20, 12), (-70, -35, -35, 0), (-73, -53, -56, -20),
    (-10, 0, 43, 50), (0, 30, 45, 60), (5, 30, 55, 70), (30, 60, 45, 68),
    (-17, 10, 5, 35), (10, 35, 0, 32), (35, 52, -5, 15), (12, 33, -35, 0),
    (43, 50, -25, -12),
    (60, 180, 50, 77), (45, 90, 35, 50), (75, 135, 20, 53), (68, 97, 8, 35),
    (92, 108, 5, 28), (95, 141, -10, 5), (129, 146, 31, 45), (35, 60, 12, 42),
    (126, 130, 34, 40),
    (112, 154, -39, -10), (166, 178, -47, -34), (131, 150, -9, -1),
]


# --------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------

def text_w(draw, s, font):
    try:
        return draw.textlength(s, font=font)
    except Exception:
        return len(s) * 6


def wrap(draw, s, font, max_w, max_lines=None):
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" ,;:") + "..."
    return lines


def fit(draw, s, font, max_w):
    if text_w(draw, s, font) <= max_w:
        return s
    while s and text_w(draw, s + "...", font) > max_w:
        s = s[:-1]
    return s.rstrip(" ,;:") + "..."


def draw_lines(draw, x, y, lines, font, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def badge(draw, x, y, label):
    f = get_font(8, bold=True)
    w = int(text_w(draw, label, f)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=3,
                           fill=BADGE_COLORS.get(label, GREY))
    draw.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


# --------------------------------------------------------------------------
# Sections
# --------------------------------------------------------------------------

def draw_masthead(draw):
    draw.rectangle([0, 0, W, 78], fill=RED)
    draw.text((24, 6), "THURSDAY 3 DECEMBER 2026",
              font=get_font(44, bold=True), fill=(255, 255, 255))
    draw.text((26, 54),
              "43 dated stories - 10 regions - every story happened or was "
              "first reported on 3 December 2026 (UTC)",
              font=get_font(14, bold=True), fill=AMBER)


def draw_numbers(draw, y):
    n = len(NUMBERS)
    cw = (W - 48) // n
    for i, (big, label) in enumerate(NUMBERS):
        x = 24 + i * cw
        draw.rectangle([x, y, x + cw - 6, y + 44], fill=(255, 255, 255),
                       outline=CARD_EDGE)
        draw.text((x + 8, y + 3), big, font=get_font(17, bold=True), fill=RED)
        ly = y + 25
        for ln in label.split("\n"):
            draw.text((x + 8, ly), ln, font=get_font(8), fill=INK)
            ly += 9
    return y + 50


def draw_timeline(draw, y):
    draw.text((24, y), "UTC TIMELINE - 3 DECEMBER",
              font=get_font(11, bold=True), fill=NAVY)
    line_y = y + 28
    x0, x1 = 40, W - 40
    draw.line([x0, line_y, x1, line_y], fill=NAVY, width=2)
    ft = get_font(10, bold=True)
    fl = get_font(8)
    for i, (t, label) in enumerate(TIMELINE):
        x = x0 + int((x1 - x0) * i / max(1, len(TIMELINE) - 1))
        draw.ellipse([x - 4, line_y - 4, x + 4, line_y + 4], fill=RED)
        draw.text((x - text_w(draw, t, ft) / 2, line_y - 16), t, font=ft,
                  fill=INK)
        ly = line_y + 8
        for ln in label.split("\n"):
            draw.text((x - text_w(draw, ln, fl) / 2, ly), ln, font=fl,
                      fill=(45, 47, 54))
            ly += 9
    return y + 58


def region_counts():
    counts = {}
    for c in CARDS:
        counts[c[1]] = counts.get(c[1], 0) + 1
    for r, _ in BRIEFS:
        counts[r] = counts.get(r, 0) + 1
    order = ["EUROPE", "MIDDLE EAST", "EAST ASIA", "SOUTH ASIA",
             "NORTH AMERICA", "LATIN AMERICA", "CARIBBEAN", "AFRICA",
             "OCEANIA", "GLOBAL"]
    return [(r, counts.get(r, 0)) for r in order]


def draw_tabs(draw, y):
    f = get_font(9, bold=True)
    x = 24
    for region, n in region_counts():
        label = "%s %d" % (region, n)
        w = int(text_w(draw, label, f)) + 14
        draw.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=NAVY)
        draw.text((x + 7, y + 3), label, font=f, fill=(255, 255, 255))
        x += w + 5
    return y + 22


def draw_card(draw, x, y, w, h, card):
    num, region, kicker, title, summary, bdg, source, lon, lat = card
    draw.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_EDGE)
    # number chip
    draw.ellipse([x + 6, y + 6, x + 24, y + 24], fill=RED)
    ns = str(num)
    fn = get_font(11, bold=True)
    draw.text((x + 15 - text_w(draw, ns, fn) / 2, y + 8), ns, font=fn,
              fill=(255, 255, 255))
    draw.text((x + 30, y + 8), kicker, font=get_font(8, bold=True), fill=RED)
    ty = draw_lines(draw, x + 30, y + 18,
                    wrap(draw, title, get_font(11, bold=True), w - 38, 2),
                    get_font(11, bold=True), INK, 12)
    draw_lines(draw, x + 8, ty + 1,
               wrap(draw, summary, get_font(8), w - 16, 2),
               get_font(8), (45, 47, 54), 10)
    bw = badge(draw, x + 8, y + h - 16, bdg)
    draw.text((x + 12 + bw, y + h - 14), source, font=get_font(8), fill=GREY)


def draw_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(235, 240, 245),
                   outline=CARD_EDGE)
    draw.text((x + 8, y + 5), "WHERE IT HAPPENED",
              font=get_font(10, bold=True), fill=NAVY)

    def proj(lon, lat):
        px = x + 8 + (lon + 180) / 360.0 * (w - 16)
        py = y + 22 + (78 - lat) / 140.0 * (h - 30)
        return px, py

    step = 7
    gx = x + 10
    while gx < x + w - 8:
        gy = y + 24
        while gy < y + h - 6:
            lon = (gx - x - 8) / (w - 16) * 360 - 180
            lat = 78 - (gy - y - 22) / (h - 30) * 140
            for (a, b, c, d) in LAND:
                if a <= lon <= b and c <= lat <= d:
                    draw.ellipse([gx - 1, gy - 1, gx + 1, gy + 1],
                                 fill=(150, 165, 180))
                    break
            gy += step
        gx += step
    fn = get_font(8, bold=True)
    for card in CARDS:
        px, py = proj(card[7], card[8])
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                     outline=(255, 255, 255))
        ns = str(card[0])
        draw.text((px - text_w(draw, ns, fn) / 2, py - 5), ns, font=fn,
                  fill=(255, 255, 255))


def draw_date_check(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(255, 251, 235),
                   outline=(200, 170, 60))
    draw.text((x + 8, y + 5), "DATE CHECK - LEFT OUT (NOT 3 DEC)",
              font=get_font(10, bold=True), fill=(120, 90, 10))
    f = get_font(9)
    ly = y + 22
    for item in DATE_CHECK:
        draw.text((x + 8, ly), "-", font=f, fill=(120, 90, 10))
        draw.text((x + 16, ly), fit(draw, item, f, w - 24), font=f,
                  fill=(60, 50, 20))
        ly += 13
    ly += 4
    draw.text((x + 8, ly), "BADGES:", font=get_font(9, bold=True),
              fill=(120, 90, 10))
    ly += 13
    for label, desc in [("OFFICIAL", "on the record / official source"),
                        ("REPORTED", "reputable reporting"),
                        ("CLAIM", "one side's account, unverified")]:
        badge(draw, x + 8, ly, label)
        draw.text((x + 78, ly + 2), desc, font=get_font(8),
                  fill=(60, 50, 20))
        ly += 16


def draw_briefs(draw, y):
    draw.text((24, y), "ALSO ON 3 DECEMBER - 30 more dated stories",
              font=get_font(12, bold=True), fill=NAVY)
    y += 17
    f = get_font(9)
    fr = get_font(7, bold=True)
    ncols = 3
    col_w = (W - 48) // ncols
    per_col = (len(BRIEFS) + ncols - 1) // ncols
    short = {"MIDDLE EAST": "M.EAST", "EAST ASIA": "E.ASIA",
             "SOUTH ASIA": "S.ASIA", "NORTH AMERICA": "N.AMER",
             "LATIN AMERICA": "LATAM", "CARIBBEAN": "CARIB",
             "EUROPE": "EUR", "AFRICA": "AFR", "OCEANIA": "OCE",
             "GLOBAL": "GLO"}
    for i, (region, text) in enumerate(BRIEFS):
        col = i // per_col
        row = i % per_col
        x = 24 + col * col_w
        yy = y + row * 15
        tag = short.get(region, region)
        draw.text((x, yy), tag, font=fr, fill=RED)
        draw.text((x + 42, yy), fit(draw, text, f, col_w - 50), font=f,
                  fill=(45, 47, 54))
    return y + per_col * 15


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    draw_masthead(draw)
    y = draw_numbers(draw, 84)
    y = draw_timeline(draw, y + 2)
    y = draw_tabs(draw, y + 2)

    left_x, left_w = 24, 616
    right_x, right_w = 652, W - 652 - 24
    card_w = (left_w - 6) // 2
    card_h = 80
    gap = 3
    for i, card in enumerate(CARDS):
        col = i % 2
        row = i // 2
        cx = left_x + col * (card_w + gap)
        cy = y + row * (card_h + gap)
        draw_card(draw, cx, cy, card_w, card_h, card)
    cards_bottom = y + 7 * (card_h + gap) - gap

    draw_map(draw, right_x, y, right_w, 252)
    draw_date_check(draw, right_x, y + 260, right_w,
                    cards_bottom - (y + 260))

    y = cards_bottom + 8
    draw_briefs(draw, y)

    draw.text((24, H - 14),
              "Every story above happened or was first reported on "
              "3 December 2026 (UTC). Sources on each card. - "
              "make.fun news-image-20261203",
              font=get_font(9), fill=GREY)

    here = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(here, "entry.png")
    img.save(out_path, "PNG", optimize=False)
    print("wrote %s (%d bytes)" % (out_path, os.path.getsize(out_path)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
