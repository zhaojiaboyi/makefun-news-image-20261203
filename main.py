#!/usr/bin/env python3
"""news-image-20261203: one 1024x1024 page summing up 3 December 2026 (UTC).

Deterministic: fixed data, no network, no randomness. Writes /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png when set).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# ---------- palette ----------
PAPER = (247, 243, 235)
INK = (24, 24, 28)
MUTED = (96, 96, 104)
RULE = (210, 202, 188)
CARD_BG = (255, 253, 248)
CARD_EDGE = (196, 188, 172)
RED = (176, 32, 40)
NAVY = (28, 52, 96)
TEAL = (16, 108, 104)
BADGE = {
    "OFFICIAL": (28, 52, 96),
    "CONFIRMED": (16, 108, 104),
    "REPORTED": (120, 96, 20),
    "CLAIM": (176, 32, 40),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

F_MAST = font("DejaVuSerif-Bold.ttf", 62)
F_SUB = font("DejaVuSans-Bold.ttf", 15)
F_NUM = font("DejaVuSans-Bold.ttf", 26)
F_NUMLAB = font("DejaVuSans.ttf", 10)
F_TIME = font("DejaVuSans-Bold.ttf", 11)
F_TIMELAB = font("DejaVuSans.ttf", 9)
F_TAB = font("DejaVuSans-Bold.ttf", 11)
F_KICK = font("DejaVuSans-Bold.ttf", 10)
F_HEAD = font("DejaVuSans-Bold.ttf", 13)
F_BODY = font("DejaVuSans.ttf", 10)
F_SRC = font("DejaVuSansMono-Oblique.ttf", 9)
F_BADGE = font("DejaVuSans-Bold.ttf", 8)
F_BRIEF = font("DejaVuSans.ttf", 9)
F_SECT = font("DejaVuSans-Bold.ttf", 13)
F_SMALL = font("DejaVuSans.ttf", 9)
F_PIN = font("DejaVuSans-Bold.ttf", 8)

# ---------- data (all events dated 3 Dec 2026 UTC) ----------
NUMBERS = [
    ("4+", "killed in Kyiv\nmall strike"),
    ("177–65", "India upper-house\ndelimitation vote"),
    ("500", "Gaza force troops\nwithin 60 days"),
    ("181k", "US jobless claims,\nlowest since 1969"),
    ("−14%", "Bitcoin intraday\nafter NSA warning"),
    ("20:14", "UTC Europa Clipper\nclosest approach"),
]

TIMELINE = [
    ("06:20", "Paris nuclear\ndeclaration due"),
    ("09:43", "UK ransom-ban\nplan published"),
    ("11:30", "Kyiv mall strike\nconfirmed"),
    ("16:31", "Gaza force:\n500 in 60 days"),
    ("18:02", "Oil down,\ngold up"),
    ("19:37", "E3 advisers\nin Washington"),
    ("20:14", "Europa Clipper\nflyby"),
    ("20:17", "Haiti facilities\nsecured"),
]

REGIONS = [
    ("EUROPE", 13), ("MIDDLE EAST", 6), ("EAST ASIA", 5), ("SOUTH ASIA", 3),
    ("N. AMERICA", 6), ("LATIN AMERICA", 1), ("CARIBBEAN", 1), ("AFRICA", 3),
    ("OCEANIA", 2), ("GLOBAL", 3),
]

# number, kicker, headline, summary, badge, source, (lon, lat) for map pin
CARDS = [
    (1, "EUROPE · WAR", "Russian strike hits Kyiv mall, at least 4 killed",
     "Roof of Obolon shopping centre hit in the morning; mayor confirms deaths.",
     "OFFICIAL", "BBC / Reuters", (30.5, 50.4)),
    (2, "MIDDLE EAST · WAR", "Tanker explodes on sea mine leaving Hormuz",
     "IRGC says ship used 'unauthorised southern route' under US air cover.",
     "CLAIM", "Reuters (IRGC)", (56.5, 26.5)),
    (3, "MIDDLE EAST · WAR", "Gaza force: 500 troops could deploy in 60 days",
     "Stabilisation force commander briefs plan; initial base at Rafah.",
     "OFFICIAL", "Reuters", (34.3, 31.3)),
    (4, "MIDDLE EAST · POLITICS", "Eisenkot back on track in Israel PM bid",
     "Bennett's six faction partners break with him, will negotiate directly.",
     "REPORTED", "Reuters", (34.9, 31.8)),
    (5, "EUROPE · SECURITY", "Denmark–France nuclear deterrence declaration",
     "Frederiksen meets Macron in Paris to sign cooperation intent.",
     "OFFICIAL", "Reuters", (2.3, 48.9)),
    (6, "SOUTH ASIA · POLITICS", "India upper house passes delimitation 177–65",
     "Lok Sabha ceiling 550→850; women's reservation linked; needs state ratification.",
     "OFFICIAL", "ANI / Hindu BL", (77.2, 28.6)),
    (7, "EAST ASIA · SECURITY", "East China Sea patrols; Japan scrambles jets",
     "China cites combat-readiness patrols; Tokyo stays alert, rejects framing.",
     "REPORTED", "Reuters", (128.0, 30.0)),
    (8, "GLOBAL · CLIMATE", "WMO: strongest El Niño since records began",
     "Strongest since 1950s; expected to last to at least March 2027.",
     "OFFICIAL", "WMO / BBC", (-150.0, 0.0)),
    (9, "EUROPE · CYBER", "UK plans ban on public-sector ransom payments",
     "Hospitals, schools, councils, power, transport covered; not yet law.",
     "OFFICIAL", "GOV.UK", (-0.1, 51.5)),
    (10, "LATIN AMERICA · POLITICS", "González sets out from exile to Venezuela",
     "Opposition figure flies from Madrid after 2+ years; arrival unconfirmed.",
     "REPORTED", "Reuters", (-66.9, 10.5)),
    (11, "GLOBAL · SPACE", "Europa Clipper swings past Earth at 20:14 UTC",
     "Gravity assist ~3,300 km west of Africa; Jupiter orbit April 2030.",
     "OFFICIAL", "NASA", (-20.0, 5.0)),
    (12, "GLOBAL · MARKETS", "Bitcoin slides ~14% on AI-encryption warning",
     "NSA advisory + tech giants' call rattle crypto; gold climbs instead.",
     "REPORTED", "Investopedia", (-74.0, 40.7)),
    (13, "NORTH AMERICA · TECH", "Nvidia's Huang testifies publicly on China",
     "Senate Banking hearing; Nvidia shares down about 3% intraday.",
     "REPORTED", "Reuters", (-77.0, 38.9)),
]

BRIEFS = [
    "Germany summons Russian ambassador over Kyiv embassy damage",
    "Russia MoD: struck two cargo vessels SW of Odesa (CLAIM)",
    "Kharkiv strike injures nine, mayor confirms",
    "Canada FM Anand: on Ukraine, 'fatigue is not an option'",
    "Nobel Peace Prize chair Frydnes removed by Norway Labour",
    "Vatican review criticises Church handling of abuse survivors",
    "EU ministers back tighter limits on Russian travel visas",
    "EU accuses Meta of failing to protect users from scammers",
    "UK services PMI 53.3, nine-month high (Nov, reported today)",
    "German services PMI 55.1, strongest in over three years",
    "UK–France–Germany advisers in Washington for Ukraine talks",
    "Houthi strike kills 4 Syrian officers incl. navy commander",
    "US Army review of Port Shuaiba attack obtained by AP",
    "Nvidia chips trained Iranian satellite AI, documents say",
    "Kim Jong Un wraps up state visit to China, AP reports",
    "China core AI industry tops 1.2tn yuan, 6,600+ firms",
    "Accenture and Jio to put $240m each into AI joint venture",
    "Premji Invest fifth fund: $1.5bn for AI, chips, robotics",
    "South Korea to launch free AI services on Korean models",
    "Australia names David Hore next Victoria Cross recipient",
    "NZ commits $20m+ as Pacific battles El Niño drought",
    "Salvadoran troops secure power plant, coast guard HQ in Haiti",
    "US initial jobless claims 181k, lowest since May 1969",
    "US ISM Services 55.8 vs 54.5 consensus (Nov, out today)",
    "Salesforce shares down ~9% after earnings and guidance",
    "Nigeria Army promotes top generals incl. Boko Haram commanders",
    "DR Congo: first Bundibugyo Ebola vaccine doses in Ituri",
    "Sudan: fewer than 70,000 people remain in El Fasher",
    "ISS Expedition 75: muscle, crystal and cancer experiments",
    "FAO: farm output +62% since 2000, yet hunger persists",
]

DATE_CHECK = [
    "Nepal declares ~3,915 flood missing dead (toll 5,366) — announced 2 Dec",
    "Tech giants' joint encryption call — 2 Dec (today's market reaction kept)",
    "Zelenskyy appeal for more air defences — 2 Dec",
    "US Treasury action on UBL UAE branches — 2 Dec",
    "Epstein estate $35m settlement approved — 2 Dec",
    "Lucas County 2,500 uncounted ballots flip Ohio race — 2 Dec",
    "California AG sues Kalshi — 2 Dec",
    "India Lok Sabha delimitation vote 363 ayes — 1 Dec (upper house kept)",
    "Spotify Wrapped 2026 — dropped 2 Dec",
]

# coarse continent dot-grid, 60 cols x 22 rows; '#' = land
MAP = [
    "                                                            ",
    "      #######            #        ##########  ##########    ",
    "   ############        #####   ##########################   ",
    "  ##############      ####### ############################  ",
    "  ##############       #####  ###########################   ",
    "   ############         ###   ####### ##################    ",
    "    ##########                ######  ##################    ",
    "     ########                  ####    ################     ",
    "      ######                    ##      ##############      ",
    "       ####                              ############       ",
    "        ###                               ##########        ",
    "         ##                                ########         ",
    "         ##                                 ######          ",
    "          #                                  ####           ",
    "          #                                   ##            ",
    "           #                                  ##   #        ",
    "           ##                                #### ####      ",
    "            ##                              ##########      ",
    "             #                               ########       ",
    "             #                                ######        ",
    "                                                ####       ",
    "                                                 ##        ",
]

def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def badge(draw, x, y, label):
    c = BADGE[label]
    w = draw.textlength(label, font=F_BADGE) + 10
    draw.rounded_rectangle([x, y, x + w, y + 13], 3, fill=c)
    draw.text((x + 5, y + 2), label, font=F_BADGE, fill=(255, 255, 255))
    return w

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 22  # margin

    # ---- masthead ----
    d.text((M, 8), "3 DECEMBER 2026", font=F_MAST, fill=INK)
    sub = "THURSDAY · THE WORLD IN ONE PAGE"
    d.text((M + 2, 76), sub, font=F_SUB, fill=RED)
    right = "43 dated stories · 10 regions"
    d.text((W - M - d.textlength(right, font=F_SUB), 76), right, font=F_SUB, fill=NAVY)
    d.line([M, 100, W - M, 100], fill=INK, width=2)

    # ---- numbers strip ----
    y0 = 106
    cell_w = (W - 2 * M) / 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = M + i * cell_w
        d.text((x, y0), num, font=F_NUM, fill=NAVY if i % 2 == 0 else RED)
        for j, line in enumerate(lab.split("\n")):
            d.text((x, y0 + 30 + j * 12), line, font=F_NUMLAB, fill=MUTED)
        if i:
            d.line([x - 8, y0 + 2, x - 8, y0 + 52], fill=RULE, width=1)
    d.line([M, 164, W - M, 164], fill=RULE, width=1)

    # ---- timeline ----
    ty = 186
    d.line([M + 6, ty, W - M - 6, ty], fill=INK, width=2)
    for i, (t, lab) in enumerate(TIMELINE):
        x = M + 10 + i * (W - 2 * M - 20) / (len(TIMELINE) - 1)
        d.ellipse([x - 4, ty - 4, x + 4, ty + 4], fill=RED)
        d.text((x - d.textlength(t, font=F_TIME) / 2, ty - 18), t, font=F_TIME, fill=INK)
        for j, line in enumerate(lab.split("\n")):
            d.text((x - d.textlength(line, font=F_TIMELAB) / 2, ty + 8 + j * 11),
                   line, font=F_TIMELAB, fill=MUTED)
    d.line([M, 228, W - M, 228], fill=RULE, width=1)

    # ---- region tabs ----
    x = M
    for name, n in REGIONS:
        label = f"{name} {n}"
        w = d.textlength(label, font=F_TAB) + 14
        d.rounded_rectangle([x, 234, x + w, 252], 4, fill=NAVY)
        d.text((x + 7, 238), label, font=F_TAB, fill=(255, 255, 255))
        x += w + 6

    # ---- cards grid (3 cols x 5 rows; last row: card 13 + map) ----
    gx, gy = M, 260
    gw = W - 2 * M
    cw = (gw - 16) / 3
    ch = 90
    gap = 7
    for idx, (num, kick, head, summ, bdg, src, _ll) in enumerate(CARDS):
        col, row = idx % 3, idx // 3
        x = gx + col * (cw + gap)
        y = gy + row * (ch + gap)
        d.rounded_rectangle([x, y, x + cw, y + ch], 6, fill=CARD_BG, outline=CARD_EDGE, width=1)
        d.ellipse([x + 7, y + 7, x + 25, y + 25], fill=RED)
        ns = str(num)
        d.text((x + 16 - d.textlength(ns, font=F_PIN) / 2, y + 11), ns,
               font=F_PIN, fill=(255, 255, 255))
        d.text((x + 31, y + 9), kick, font=F_KICK, fill=TEAL)
        bw = d.textlength(bdg, font=F_BADGE) + 10
        badge(d, x + cw - 8 - bw, y + 7, bdg)
        hy = y + 26
        for line in wrap(d, head, F_HEAD, cw - 16)[:2]:
            d.text((x + 8, hy), line, font=F_HEAD, fill=INK)
            hy += 15
        sy = y + 57
        for line in wrap(d, summ, F_BODY, cw - 16)[:2]:
            d.text((x + 8, sy), line, font=F_BODY, fill=(52, 52, 58))
            sy += 12
        d.text((x + cw - 8 - d.textlength(src, font=F_SRC), y + ch - 15), src,
               font=F_SRC, fill=MUTED)

    # ---- map panel (row 5, cols 2-3) ----
    mx = gx + 1 * (cw + gap)
    my = gy + 4 * (ch + gap)
    mw = 2 * cw + gap
    mh = ch
    d.rounded_rectangle([mx, my, mx + mw, my + mh], 6, fill=(238, 242, 246),
                        outline=CARD_EDGE, width=1)
    d.text((mx + 8, my + 5), "WHERE — pins match card numbers", font=F_KICK, fill=NAVY)
    cols, rows = 60, 22
    dx = (mw - 16) / cols
    dy = (mh - 22) / rows
    for r, line in enumerate(MAP[:rows]):
        for c, ch_ in enumerate(line[:cols]):
            if ch_ == "#":
                px, py = mx + 8 + c * dx, my + 19 + r * dy
                d.ellipse([px, py, px + 2.4, py + 2.4], fill=(150, 170, 195))
    for num, _k, _h, _s, _b, _src, (lon, lat) in CARDS:
        px = mx + 8 + (lon + 180) / 360 * (mw - 16)
        py = my + 19 + (75 - lat) / 135 * (mh - 22)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED, outline=(255, 255, 255), width=1)
        ns = str(num)
        d.text((px - d.textlength(ns, font=F_PIN) / 2, py - 4), ns,
               font=F_PIN, fill=(255, 255, 255))

    # ---- briefs (3 columns) ----
    by = gy + 5 * (ch + gap) + 6
    d.text((M, by), "ALSO ON 3 DECEMBER — 30 more dated stories", font=F_SECT, fill=INK)
    d.line([M, by + 18, W - M, by + 18], fill=RULE, width=1)
    ncols = 3
    col_w = (W - 2 * M - (ncols - 1) * 14) / ncols
    per_col = (len(BRIEFS) + ncols - 1) // ncols
    for i, text in enumerate(BRIEFS):
        col, row = divmod(i, per_col)
        x = M + col * (col_w + 14)
        y = by + 24 + row * 12
        d.text((x, y), "·", font=F_BRIEF, fill=RED)
        d.text((x + 7, y), text, font=F_BRIEF, fill=(40, 40, 46))

    # ---- bottom: DATE CHECK + legend ----
    fy = by + 24 + per_col * 12 + 8
    d.line([M, fy, W - M, fy], fill=INK, width=2)
    d.text((M, fy + 6), "DATE CHECK — left out, happened on other days", font=F_SECT, fill=RED)
    yy = fy + 26
    for item in DATE_CHECK:
        d.text((M + 2, yy), "× " + item, font=F_SMALL, fill=MUTED)
        yy += 10.5
    lx = M + 640
    d.text((lx, fy + 6), "BADGES", font=F_SECT, fill=INK)
    ly = fy + 26
    for lab, desc in [("OFFICIAL", "on the record / official source"),
                      ("CONFIRMED", "confirmed by named authority"),
                      ("REPORTED", "reputable outlet reports it"),
                      ("CLAIM", "one side's account, unverified")]:
        badge(d, lx, ly, lab)
        d.text((lx + 78, ly + 2), desc, font=F_SMALL, fill=MUTED)
        ly += 17
    d.text((lx, ly + 4), "All stories dated 3 Dec 2026 (UTC)", font=F_SMALL, fill=MUTED)
    d.text((lx, ly + 16), "news-image-20261203", font=F_SMALL, fill=MUTED)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        img.save(path, "PNG")
    except OSError:
        os.makedirs("output", exist_ok=True)
        img.save(os.path.join("output", "entry.png"), "PNG")

if __name__ == "__main__":
    main()
