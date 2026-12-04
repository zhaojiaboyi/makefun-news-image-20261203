#!/usr/bin/env python3
"""News image entry for make.fun news-image-20261203.

Draws one 1024x1024 image summing up Thursday 3 December 2026 (UTC):
43 dated stories across 10 regions -- 13 numbered cards with verification
badges, 30 one-line briefs, a numbers strip, a UTC timeline, a dot-grid
world map with numbered pins, and a DATE CHECK box listing prior-day items
that were deliberately left out.

Stdlib + Pillow only, no network. Output is byte-identical across runs.
Fonts are loaded defensively: several common paths are tried, every load is
wrapped in try/except, and PIL's built-in default font is the last resort,
so the program cannot crash on a missing font in any sandbox.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# --------------------------------------------------------------------------
# Fonts (crash-proof)
# --------------------------------------------------------------------------

_FONT_PATHS = {
    "bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
    ],
    "regular": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
    ],
}

_font_cache = {}


def get_font(size, bold=False):
    """Return a font of roughly `size` px; never raises."""
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]
    font = None
    if os.environ.get("MAKEFUN_FORCE_NO_FONTS") != "1":
        for path in _FONT_PATHS["bold" if bold else "regular"]:
            try:
                font = ImageFont.truetype(path, size)
                break
            except Exception:
                font = None
    if font is None:
        try:
            font = ImageFont.load_default(size=size)
        except TypeError:
            font = ImageFont.load_default()
        except Exception:
            font = ImageFont.load_default()
    _font_cache[key] = font
    return font


# --------------------------------------------------------------------------
# Colours
# --------------------------------------------------------------------------

INK = (24, 26, 32)
PAPER = (250, 248, 243)
ACCENT = (178, 34, 52)       # masthead red
NAVY = (27, 58, 95)
GREY = (105, 108, 115)
CARD_BG = (255, 255, 255)
CARD_EDGE = (205, 200, 188)
BADGE_COLORS = {
    "OFFICIAL": (27, 94, 48),
    "CONFIRMED": (27, 94, 48),
    "REPORTED": (154, 102, 10),
    "CLAIM": (178, 34, 52),
}

# --------------------------------------------------------------------------
# Story data (all 3 December 2026; research notes: news-20261203-notes.md)
# --------------------------------------------------------------------------

# (number, kicker, title, summary, badge, source, map lon, map lat)
CARDS = [
    (1, "EUROPE · UKRAINE WAR",
     "Kyiv shopping centre hit, at least 4 killed",
     "Morning strike on the Obolon district mall; Mayor Klitschko confirmed the toll.",
     "OFFICIAL", "BBC / Reuters", 30.5, 50.4),
    (2, "MIDDLE EAST · ENERGY",
     "Tanker explodes on sea mine leaving Hormuz",
     "Tanker caught fire striking a mine on the southern exit route; covert-exit account is Iran's.",
     "CLAIM", "Reuters (IRGC statement)", 56.5, 26.5),
    (3, "MIDDLE EAST · GAZA",
     "Gaza stabilization force: 500 troops in 60 days",
     "First units could deploy to a Rafah base within 60 days, commander Jeffers briefed.",
     "OFFICIAL", "Reuters", 34.3, 31.3),
    (4, "MIDDLE EAST · ISRAEL",
     "Eisenkot back on track as Bennett bloc splits",
     "Bennett's six faction partners broke away; they will negotiate directly with Eisenkot.",
     "REPORTED", "Reuters", 35.2, 31.8),
    (5, "EUROPE · DEFENCE",
     "Denmark and France sign nuclear deterrence intent",
     "PM Frederiksen meets Macron in Paris to sign a declaration on nuclear cooperation.",
     "OFFICIAL", "Reuters 06:20Z", 2.4, 48.9),
    (6, "SOUTH ASIA · INDIA",
     "Rajya Sabha passes delimitation 177-65",
     "Lok Sabha ceiling 550 to 850, 33% women's reservation linked; states must ratify.",
     "OFFICIAL", "Hindu BusinessLine / ANI", 77.2, 28.6),
    (7, "EAST ASIA · SECURITY",
     "East China Sea patrols: Japan scrambles fighters",
     "China said combat-readiness patrols; Japan scrambled fighters vs H-6 and Y-9s.",
     "REPORTED", "Reuters", 125.0, 29.0),
    (8, "GLOBAL · CLIMATE",
     "WMO: strongest El Nino since records began",
     "Confirmed strongest since the 1950s; expected to last until at least March 2027.",
     "OFFICIAL", "WMO / BBC", -150.0, 0.0),
    (9, "EUROPE · CYBER",
     "UK to ban ransomware payments by public sector",
     "Plan covers hospitals, schools, councils, power and transport; not yet law.",
     "OFFICIAL", "GOV.UK 09:43Z / Reuters", -0.1, 51.5),
    (10, "AMERICAS · VENEZUELA",
     "Gonzalez sets out for Caracas after 2 years in exile",
     "Opposition leader at Madrid airport to fly home; arrival not yet confirmed.",
     "REPORTED", "Reuters", -66.9, 10.5),
    (11, "GLOBAL · SPACE",
     "Europa Clipper swings past Earth at 20:14 UTC",
     "Gravity-assist flyby 3,140-3,450 km west of Africa; Jupiter orbit in April 2030.",
     "OFFICIAL", "NASA", -20.0, 5.0),
    (12, "GLOBAL · MARKETS",
     "Bitcoin drops ~14% intraday to near $51k",
     "Crypto slid on NSA / AI-encryption warnings; market value under $2tn intraday.",
     "REPORTED", "Investopedia (intraday)", -74.0, 40.7),
    (13, "GLOBAL · TECH",
     "Nvidia shares slip as Huang testifies",
     "CEO Jensen Huang due to give public testimony; shares down about 3% intraday.",
     "REPORTED", "Investopedia", -122.0, 37.4),
]

BRIEFS = [
    ("EUROPE", "Germany summoned Russia's ambassador over Kyiv embassy."),
    ("EUROPE", "Russia MoD: struck two cargo vessels SW of Odesa. [CLAIM]"),
    ("EUROPE", "Kharkiv mayor confirmed a strike injured nine."),
    ("EUROPE", "Canada FM Anand: \"fatigue is not an option\" on Ukraine."),
    ("EUROPE", "Nobel Peace Prize committee head Frydnes removed."),
    ("EUROPE", "Vatican review criticised Church abuse handling."),
    ("EUROPE", "EU ministers backed tighter Russian visa limits."),
    ("EUROPE", "EU accused Meta of failing users vs scammers."),
    ("EUROPE", "EU split over EV preference scope (FR/DE/IT vs NL/CZ)."),
    ("EUROPE", "UK services PMI 53.3, nine-month high."),
    ("EUROPE", "German services PMI 55.1, best in over 3 years."),
    ("EUROPE", "E3 security advisers in Washington for Ukraine talks."),
    ("MID EAST", "Four Syrian officers killed in Houthi strike on Saudi base."),
    ("MID EAST", "US Army review of Mar 1 Port Shuaiba attack reported."),
    ("MID EAST", "Nvidia chips trained Iranian-owned satellite AI for IRGC."),
    ("ASIA-PAC", "Kim Jong Un wrapped up two-day state visit to China."),
    ("ASIA-PAC", "China core AI industry passed 1.2tn yuan, 6,600+ firms."),
    ("ASIA-PAC", "Accenture and Jio: $240m each into AI enterprise JV."),
    ("ASIA-PAC", "Premji Invest fifth fund: $1.5bn for AI, chips, robotics."),
    ("ASIA-PAC", "South Korea: free AI services on Korean models Dec 15."),
    ("ASIA-PAC", "Japan NPA: 10 prefectures misused expired licence data."),
    ("ASIA-PAC", "Australia: David Hore named next Victoria Cross recipient."),
    ("ASIA-PAC", "NZ commits $20m+ as Pacific battles El Nino drought."),
    ("AMERICAS", "Salvadoran troops secured facilities in Haiti."),
    ("AMERICAS", "US jobless claims 181k, lowest since May 1969."),
    ("AMERICAS", "US ISM Services 55.8 vs 54.5 consensus."),
    ("AMERICAS", "Salesforce shares down ~9% after earnings."),
    ("AFRICA", "Nigeria Army promoted top generals incl. war commanders."),
    ("AFRICA", "DR Congo: first Bundibugyo Ebola doses in Ituri. [REPORTED]"),
    ("AFRICA", "Sudan: fewer than 70,000 remain in El Fasher. [REPORTED]"),
]

NUMBERS = [
    ("4+", "killed in Kyiv\nmall strike"),
    ("177-65", "Rajya Sabha\ndelimitation vote"),
    ("500", "ISF troops within\n60 days"),
    ("181k", "US jobless claims,\nlowest since 1969"),
    ("-14%", "Bitcoin intraday\nto near $51k"),
    ("20:14Z", "Europa Clipper\nclosest approach"),
]

TIMELINE = [
    ("06:20", "Denmark-France nuclear declaration due in Paris"),
    ("09:43", "UK ransomware payment ban plan published"),
    ("16:31", "ISF briefing: 500 troops in 60 days"),
    ("18:02", "Markets: oil down, gold up intraday"),
    ("19:37", "E3 advisers in Washington for Ukraine talks"),
    ("20:14", "Europa Clipper closest approach"),
    ("20:17", "Salvadoran troops secure facilities in Haiti"),
]

REGION_TABS = [
    ("EUROPE", 13), ("MIDDLE EAST", 6), ("EAST ASIA", 5), ("SOUTH ASIA", 3),
    ("N. AMERICA", 6), ("LATIN AMERICA", 1), ("CARIBBEAN", 1), ("AFRICA", 3),
    ("OCEANIA", 2), ("GLOBAL", 3),
]

DATE_CHECK = [
    "Nepal flood missing declared dead (2 Dec)",
    "Spotify Wrapped 2026 drop (2 Dec)",
    "US Treasury action on UBL UAE branches (2 Dec)",
    "Zelenskyy air-defence appeal (2 Dec)",
    "Tech giants' encryption call (2 Dec)",
    "Epstein estate $35m settlement (2 Dec)",
    "Lucas County uncounted ballots (2 Dec)",
    "California AG Kalshi lawsuit (2 Dec)",
    "India Lok Sabha delimitation vote (1 Dec)",
]

# Coarse landmass grid for the dot map ('#' = land). 64 x 32.
WORLD = [
    "                                                                ",
    "      ####   ##                                                 ",
    "   ######### ######        ##  ###                              ",
    "  #############  ###    #################  ###                   ",
    " ###############  #  ###################### ####                  ",
    "  #############   ##################################            ",
    "   ##########    ####################################           ",
    "    ########      ##################################            ",
    "     ######        ################################             ",
    "      ####          ########  ###################               ",
    "       ###           ######    ##################               ",
    "        ##            ####      ################                ",
    "        ##             ###       ##############                 ",
    "         #             ##         ############                  ",
    "         #              #          ##########                   ",
    "         ##                        #########                    ",
    "          ##                        ########                    ",
    "           ##                        ######                     ",
    "            #                         ####                      ",
    "            #                          ##                       ",
    "            ##                         ##                       ",
    "             #                                                  ",
    "             #                                                  ",
    "                                                                ",
]


# --------------------------------------------------------------------------
# Drawing helpers
# --------------------------------------------------------------------------

def text_w(draw, s, font):
    try:
        return draw.textlength(s, font=font)
    except Exception:
        return len(s) * max(1, font.size // 2 if hasattr(font, "size") else 6)


def wrap(draw, s, font, max_w, max_lines=None):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,;:") + "..."
    return lines


def draw_lines(draw, x, y, lines, font, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def badge(draw, x, y, label):
    f = get_font(10, bold=True)
    w = int(text_w(draw, label, f)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=3,
                           fill=BADGE_COLORS.get(label, GREY))
    draw.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


# --------------------------------------------------------------------------
# Sections
# --------------------------------------------------------------------------

def draw_masthead(draw):
    draw.rectangle([0, 0, W, 78], fill=INK)
    draw.rectangle([0, 78, W, 83], fill=ACCENT)
    f1 = get_font(47, bold=True)
    title = "THURSDAY 3 DECEMBER 2026"
    draw.text((24, 6), title, font=f1, fill=(255, 255, 255))
    f2 = get_font(16, bold=True)
    sub = "43 dated stories  ·  10 regions  ·  all from 3 December 2026 (UTC)"
    draw.text((26, 55), sub, font=f2, fill=(255, 196, 0))


def draw_numbers(draw, y):
    n = len(NUMBERS)
    cw = W // n
    fb = get_font(22, bold=True)
    fs = get_font(10)
    for i, (big, small) in enumerate(NUMBERS):
        x = i * cw
        draw.rectangle([x + 4, y, x + cw - 4, y + 44], fill=(255, 255, 255),
                       outline=CARD_EDGE, width=1)
        draw.text((x + 10, y + 2), big, font=fb, fill=ACCENT)
        draw_lines(draw, x + 10, y + 26, small.split("\n"), fs, GREY, 11)
    return y + 46


def draw_timeline(draw, y):
    draw.text((24, y), "UTC TIMELINE — 3 DEC", font=get_font(12, bold=True), fill=NAVY)
    y += 16
    x0, x1 = 30, W - 30
    draw.line([x0, y + 6, x1, y + 6], fill=NAVY, width=2)
    ft = get_font(11, bold=True)
    fl = get_font(9)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        x = x0 + int((x1 - x0) * i / (n - 1))
        draw.ellipse([x - 4, y + 2, x + 4, y + 10], fill=ACCENT)
        if i == n - 1:
            lx = W - 24 - 118
            ly = y + 38
        else:
            lx = min(x - 14, W - 132)
            ly = y + 26
        draw.text((lx, y + 13), t, font=ft, fill=INK)
        lines = wrap(draw, label, fl, 118, max_lines=2)
        draw_lines(draw, lx, ly, lines, fl, GREY, 9)
    return y + 57


def draw_tabs(draw, y):
    f = get_font(11, bold=True)
    x = 24
    for name, count in REGION_TABS:
        label = "%s %d" % (name, count)
        w = int(text_w(draw, label, f)) + 14
        draw.rounded_rectangle([x, y, x + w, y + 17], radius=4, fill=NAVY)
        draw.text((x + 7, y + 3), label, font=f, fill=(255, 255, 255))
        x += w + 6
    return y + 24


def draw_card(draw, x, y, w, h, card):
    num, kicker, title, summary, bdg, source, _lon, _lat = card
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=CARD_BG,
                           outline=CARD_EDGE, width=1)
    # number disc
    draw.ellipse([x + 7, y + 7, x + 29, y + 29], fill=ACCENT)
    fn = get_font(13, bold=True)
    ns = str(num)
    draw.text((x + 18 - text_w(draw, ns, fn) / 2, y + 11), ns, font=fn,
              fill=(255, 255, 255))
    tx = x + 36
    draw.text((tx, y + 5), kicker, font=get_font(9, bold=True), fill=NAVY)
    ft = get_font(13, bold=True)
    lines = wrap(draw, title, ft, w - 46, max_lines=2)
    yy = draw_lines(draw, tx, y + 17, lines, ft, INK, 13)
    badge_top = y + h - 19
    fs = get_font(10)
    lines = wrap(draw, summary, fs, w - 46, max_lines=2)
    for ln in lines:
        if yy + 11 > badge_top - 1:
            break
        draw.text((tx, yy), ln, font=fs, fill=(60, 62, 68))
        yy += 11
    bw = badge(draw, tx, badge_top, bdg)
    draw.text((tx + bw + 6, badge_top + 3), source, font=get_font(9), fill=GREY)


def draw_map(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=(232, 238, 245),
                           outline=CARD_EDGE, width=1)
    draw.text((x + 8, y + 5), "WHERE IT HAPPENED — pins match card numbers",
              font=get_font(10, bold=True), fill=NAVY)
    gx0, gy0 = x + 8, y + 24
    gw, gh = w - 16, h - 32
    rows = len(WORLD)
    cols = max(len(r) for r in WORLD)
    dx = gw / cols
    dy = gh / rows
    for r, row in enumerate(WORLD):
        for c, ch in enumerate(row):
            if ch == "#":
                px = gx0 + c * dx
                py = gy0 + r * dy
                draw.ellipse([px, py, px + 3, py + 3], fill=(140, 165, 195))
    fn = get_font(9, bold=True)
    for card in CARDS:
        num, _k, _t, _s, _b, _src, lon, lat = card
        px = gx0 + (lon + 180) / 360.0 * gw
        py = gy0 + (90 - lat) / 180.0 * gh
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=ACCENT,
                     outline=(255, 255, 255), width=1)
        ns = str(num)
        draw.text((px - text_w(draw, ns, fn) / 2, py - 5), ns, font=fn,
                  fill=(255, 255, 255))


def draw_date_check(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=(252, 244, 224),
                           outline=(200, 170, 90), width=1)
    draw.text((x + 8, y + 6), "DATE CHECK — left out on purpose",
              font=get_font(11, bold=True), fill=(120, 85, 0))
    draw.text((x + 8, y + 22), "These happened before 3 Dec, so they are NOT in today's news:",
              font=get_font(9), fill=(120, 85, 0))
    f = get_font(10)
    yy = y + 38
    for item in DATE_CHECK:
        draw.text((x + 10, yy), "x", font=get_font(10, bold=True), fill=ACCENT)
        lines = wrap(draw, item, f, w - 30, max_lines=2)
        yy = draw_lines(draw, x + 22, yy, lines, f, (90, 70, 20), 12) + 1
    yy += 4
    draw.text((x + 8, yy), "BADGES:", font=get_font(10, bold=True), fill=INK)
    yy += 14
    for label, desc in [
        ("OFFICIAL", "on the record / primary source"),
        ("REPORTED", "credible reporting, not yet official"),
        ("CLAIM", "one side's account, unverified"),
    ]:
        bw = badge(draw, x + 8, yy, label)
        draw.text((x + 8 + bw + 6, yy + 2), desc, font=get_font(9), fill=GREY)
        yy += 18


def fit(draw, s, font, max_w):
    """Truncate s with an ellipsis until it fits max_w pixels."""
    if text_w(draw, s, font) <= max_w:
        return s
    while s and text_w(draw, s + "...", font) > max_w:
        s = s[:-1]
    return s.rstrip(" ,;:") + "..."


def draw_briefs(draw, y):
    draw.text((24, y), "ALSO ON 3 DECEMBER — 30 more dated stories",
              font=get_font(13, bold=True), fill=NAVY)
    y += 16
    f = get_font(9)
    fr = get_font(8, bold=True)
    ncols = 3
    col_w = (W - 48) // ncols
    per_col = (len(BRIEFS) + ncols - 1) // ncols
    for i, (region, text) in enumerate(BRIEFS):
        col = i // per_col
        row = i % per_col
        x = 24 + col * col_w
        yy = y + row * 12
        draw.text((x, yy), region, font=fr, fill=ACCENT)
        draw.text((x + 54, yy), fit(draw, text, f, col_w - 60), font=f,
                  fill=(45, 47, 54))
    return y + per_col * 12


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    draw_masthead(draw)
    y = draw_numbers(draw, 88)
    y = draw_timeline(draw, y + 2)
    y = draw_tabs(draw, y + 2)

    # Cards: 2 columns x 7 rows on the left; map + date check on the right.
    left_x, left_w = 24, 620
    right_x, right_w = 656, W - 656 - 24
    card_w = (left_w - 8) // 2
    card_h = 88
    gap = 3
    for i, card in enumerate(CARDS):
        col = i % 2
        row = i // 2
        cx = left_x + col * (card_w + gap)
        cy = y + row * (card_h + gap)
        draw_card(draw, cx, cy, card_w, card_h, card)
    cards_bottom = y + 7 * (card_h + gap) - gap

    draw_map(draw, right_x, y, right_w, 270)
    draw_date_check(draw, right_x, y + 278, right_w, cards_bottom - (y + 278))

    y = cards_bottom + 6
    y = draw_briefs(draw, y)

    draw.text((24, H - 13),
              "Every story above happened or was first reported on 3 December 2026 (UTC). "
              "Sources on each card. · make.fun news-image-20261203",
              font=get_font(9), fill=GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except Exception:
        out_dir = "output"
        os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, "PNG", optimize=False)
    print("wrote %s (%d bytes)" % (out_path, os.path.getsize(out_path)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
