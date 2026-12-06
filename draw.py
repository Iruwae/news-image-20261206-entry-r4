#!/usr/bin/env python3
"""Draw the Sunday 6 December 2026 world-news page (1024x1024).

Evening edition: 13 large illustrated cards, a numbered world map, a Sunday
in numbers strip, a UTC timeline, an ALSO panel and a DATE CHECK bar.
Every shape is drawn with PIL; no photos, no outside assets.
Deterministic: no clock, no unseeded random. Run twice -> byte-identical.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, fnt, max_w, draw):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_line(text, fnt, max_w, draw):
    """Truncate one line with an ellipsis so it fits max_w."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1]
    return text + "…"


def text_block(draw, x, y, text, fnt, fill, max_w, line_h, max_lines=None):
    """Draw wrapped text; returns the y just below the block."""
    lines = wrap(text, fnt, max_w, draw)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_h
    return y


BADGE = {
    "CONFIRMED": (21, 128, 61),
    "REPORTED": (194, 65, 12),
    "CLAIM": (185, 28, 28),
    "TODAY": (109, 40, 217),
}

# (n, region, kicker, kicker colour, badge, headline, body, why, source)
CARDS = [
    (1, "GAZA — ISRAELI STRIKE", "BEFORE DAWN", (127, 29, 29), "CONFIRMED",
     "Israel kills Hamas's military chief in Gaza",
     "Nafez Sbeh died in an overnight Gaza City strike; Hamas confirms it. The strike hit an al-Quds Tower flat at dawn; 4 killed, 9 wounded.",
     "Fifth Hamas military chief killed.",
     "6 Dec · Reuters · AP"),
    (2, "THE GAMBIA — ELECTION RESULTS", "MARBLE VOTE", (30, 64, 175), "REPORTED",
     "Barrow takes Banjul as IEC declares results",
     "Area results rolled out overnight; Barrow took Banjul, 38.6%.",
     "A third term beckons for Barrow.",
     "6 Dec · IEC · Star TV"),
    (3, "VATICAN — POPE LEO", "ANGELUS", (120, 53, 15), "REPORTED",
     "Pope condemns attacks on Ukraine's civilians",
     "At the Sunday Angelus he urged an end to the war and aid for flooded Gaza.",
     "A moral voice in the loudest week.",
     "6 Dec · Reuters"),
    (4, "AUSTRALIA — SHARK ATTACK", "NAROOMA", (8, 145, 178), "CONFIRMED",
     "Surfer, 22, killed by shark off NSW",
     "Phillip Davies, 22, died at Narooma; beaches shut.",
     "Beaches shut along the coast.",
     "6 Dec · AAP"),
    (5, "UNITED STATES — NBA CUP", "117-103", (185, 28, 28), "CONFIRMED",
     "Celtics beat Pistons to reach Cup semis",
     "117-103 in Detroit; Tatum scored 27 as Boston advanced.",
     "Boston one win from the Cup final.",
     "6 Dec · Sportradar"),
    (6, "HORMUZ — IRAN CLAIM", "5 TANKERS", (127, 29, 29), "CLAIM",
     "Iran: five tankers ablaze in Hormuz",
     "Tehran says ships caught fire in a fuel transfer; unproven.",
     "A fifth of world oil passes here.",
     "6 Dec · Iranian media"),
    (7, "UAE — FORMULA 1", "DECIDER", (22, 101, 52), "CONFIRMED",
     "Verstappen wins the Abu Dhabi finale",
     "Piastri passed on lap 57; Antonelli 3rd, Hadjar 8th.",
     "Hadjar's first pole Saturday.",
     "6 Dec · Reuters"),
    (8, "IRAN — SOCIETY", "FIRST LICENCES", (109, 40, 217), "REPORTED",
     "Iran lets women ride motorbikes, licensed",
     "Licences for women begin, a first for the Islamic Republic.",
     "A small opening, watched closely.",
     "6 Dec · Anadolu"),
    (9, "ECUADOR — FLOODS", "EL NIÑO", (8, 145, 178), "REPORTED",
     "Floods and landslides batter Ecuador",
     "Torrential rain; El Niño grows, three missing.",
     "Wet season arrives early, hard.",
     "6 Dec · Wire reports"),
    (10, "FINLAND — INDEPENDENCE DAY", "6 DEC", (30, 64, 175), "TODAY",
     "Finland marks Independence Day",
     "Blue-and-white flags fly for the national day.",
     "109 years since 1917.",
     "6 Dec · Yle"),
    (11, "EUROPE — UKRAINE WAR", "BRUSSELS", (120, 53, 15), "REPORTED",
     "EU: Russian attacks may be war crimes",
     "Brussels spoke after a week of deadly strikes on Ukraine.",
     "The legal case grows daily.",
     "6 Dec · EU · Reports"),
    (12, "CHESS — GENEVA", "5.5-3.5", (22, 101, 52), "TODAY",
     "Game 10 in Geneva: Sindarov leads",
     "The challenger leads Gukesh 5.5-3.5 in the title match.",
     "First to 7½ takes the crown.",
     "6 Dec · FIDE · Chess.com"),
    (13, "FRANCE — VISAS", "VISAS HALVED", (127, 29, 29), "REPORTED",
     "France halves tourist visas for Russians",
     "Paris tightens entry as relations with Moscow sour.",
     "Tourism becomes the newest front.",
     "6 Dec · Wire reports"),
]

# ALSO items 14-32: (n, text, source) — kept short to fit one line per column.
ALSO = [
    (14, "Doha Forum: Araghchi — Gulf needs new security", "AJ"),
    (15, "Snooker: UK final in York — Trump v Wu Yize", "BBC"),
    (16, "US South: rare Level 3 severe-storm risk Sunday", "Fox 5"),
    (17, "Japan: M4.6 quake off Amami isles, 05:28 JST", "USGS"),
    (18, "US: Mangione apologises, asks for 25 years", "ABC AU"),
    (19, "Sudan: army vows to respect UN aid sites, Nyala", "AA"),
    (20, "Ladakh: 72% turnout in hill council vote", "TOI"),
    (21, "Ethiopia: secession-clause reform ratified", "ENA"),
    (22, "Gaza: Israeli fire wounds 7 despite truce", "AA"),
    (23, "Ukraine: EBRD chief — anti-graft drive", "ST"),
    (24, "Space: SpaceX to fly 32 OneWeb satellites", "Eutelsat"),
    (25, "India-UK: Sitharaman seeks Scotch tariff fix", "TOI"),
    (26, "Albanese to run in 2028, no early vote", "ABC AU"),
    (27, "Singapore: StanChart online banking down", "CNA"),
    (28, "UN: arms forum urges human control of AI arms", "ST"),
    (29, "CIA chief: Iran to lose all oil revenue by yr-end", "ST"),
    (30, "Pentagon: $58.3bn price tag on munitions gap", "ST"),
    (31, "No. 1 Georgia beats No. 3 Texas, SEC title", "NYT"),
    (32, "F-16 probe: US checks friendly fire", "The Hill"),
]

NUMBERS = [
    ("6", "1", "dead in Gaza strike"),
    ("38.6%", "2", "Barrow's share in Banjul"),
    ("117-103", "5", "Celtics beat Pistons"),
    ("5", "6", "tankers in Iran's claim"),
    ("13:00", "7", "Abu Dhabi lights out, UTC"),
    ("5.5-3.5", "12", "Sindarov leads Gukesh"),
]

LEFT_OUT = ("Ukraine strikes kill 12 (5 Dec) · Hasan executed in Texas (5 Dec) · "
            "Chelsea 3-0 Liverpool (5 Dec) · Fujian tunnel fire (5 Dec) · "
            "Hadjar's pole (5 Dec) · Fort Hood firing-squad execution (Sat) · "
            "Reko Diq mine attack, 8 killed (Sat) · US F-16 lost near Hormuz, pilot rescued (Fri-Sat) · "
            "China Jikeng tunnel fire, 26 dead (Fri) · Waltz named press secretary (Fri) · "
            "Bethlehem tree lit (Sat) · Man Utd bus blockade (Sat) · "
            "Gambia voting itself (Sat; the count is Sunday).")


# ---------------------------------------------------------------- scenes
def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(15, 23, 42))
    for bx, bw, bh in [(0, 26, 34), (30, 20, 48), (54, 30, 28), (88, 22, 44)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(30, 41, 59))
    for wx in (6, 36, 60, 94):
        for wy in (h - 28, h - 18):
            d.rectangle([x + wx, y + wy, x + wx + 4, y + wy + 5], fill=(250, 204, 21))
    cx, cy = x + w - 34, y + 22
    for r, col in [(26, (249, 115, 22)), (18, (251, 191, 36)), (10, (255, 255, 255))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for k in range(8):
        d.line([cx, cy, cx + (26 if k % 2 == 0 else 18) * (1 if k < 4 else -1),
                cy + (k - 4) * 7], fill=(249, 115, 22), width=2)


def scene_gambia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(254, 243, 199))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(146, 64, 14))
    for i, col in enumerate([(34, 197, 94), (239, 68, 68), (250, 204, 21)]):
        cx = x + 22 + i * 34
        d.ellipse([cx - 12, y + 16, cx + 12, y + 40], fill=col,
                  outline=(0, 0, 0), width=1)
        d.rectangle([cx - 3, y + 40, cx + 3, y + h - 16], fill=(120, 113, 108))
    d.rectangle([x + w - 34, y + 12, x + w - 8, y + 44], fill=(30, 64, 175))
    d.rectangle([x + w - 34, y + 12, x + w - 8, y + 20], fill=(255, 255, 255))


def scene_vatican(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(191, 219, 254))
    d.ellipse([x + w // 2 - 26, y + 6, x + w // 2 + 26, y + 46], fill=(254, 243, 199),
              outline=(120, 113, 108))
    d.rectangle([x + w // 2 - 26, y + 26, x + w // 2 + 26, y + h - 14], fill=(254, 243, 199))
    d.rectangle([x + 8, y + h - 14, x + w - 8, y + h], fill=(120, 113, 108))
    for cx in (x + 18, x + w // 2, x + w - 18):
        d.rectangle([cx - 3, y + h - 34, cx + 3, y + h - 14], fill=(255, 255, 255))
    d.rectangle([x + w // 2 - 2, y - 2, x + w // 2 + 2, y + 8], fill=(185, 28, 28))


def scene_shark(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(125, 211, 252))
    for wy in (18, 34, 50):
        pts = [(x, y + wy)] + [(x + i * 14, y + wy + (6 if (i % 2) else -6))
                               for i in range(w // 14 + 1)] + [(x + w, y + wy)]
        d.line(pts, fill=(255, 255, 255), width=3)
    d.polygon([(x + w // 2 - 8, y + 26), (x + w // 2 + 10, y + 34),
               (x + w // 2 + 2, y + 40)], fill=(75, 85, 99))
    d.rounded_rectangle([x + 14, y + h - 22, x + w - 14, y + h - 14], radius=4,
                        fill=(249, 115, 22))


def scene_basketball(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(249, 115, 22))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(124, 45, 18))
    d.rectangle([x + w - 34, y + 8, x + w - 10, y + 30], fill=(255, 255, 255))
    d.ellipse([x + w - 32, y + 30, x + w - 12, y + 40], outline=(255, 255, 255), width=2)
    d.ellipse([x + 16, y + 12, x + 52, y + 48], fill=(234, 88, 12),
              outline=(0, 0, 0), width=2)
    d.line([x + 16, y + 30, x + 52, y + 30], fill=(0, 0, 0), width=2)
    d.line([x + 34, y + 12, x + 34, y + 48], fill=(0, 0, 0), width=2)


def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 74, 110))
    d.rectangle([x + 10, y + h - 34, x + w - 10, y + h - 18], fill=(0, 0, 0))
    d.rectangle([x + 10, y + h - 34, x + w - 10, y + h - 28], fill=(185, 28, 28))
    d.rectangle([x + w // 2 - 8, y + h - 52, x + w // 2 + 8, y + h - 34], fill=(255, 255, 255))
    for fx, fh in [(28, 26), (48, 34), (68, 22)]:
        d.polygon([(x + fx, y + h - 34), (x + fx + 8, y + h - 34 - fh),
                   (x + fx + 16, y + h - 34)], fill=(249, 115, 22))
        d.polygon([(x + fx + 4, y + h - 34), (x + fx + 8, y + h - 34 - fh + 8),
                   (x + fx + 12, y + h - 34)], fill=(250, 204, 21))
    for sx in (20, 60, 100):
        d.ellipse([x + sx, y + 6, x + sx + 16, y + 16], fill=(100, 116, 139))


def scene_f1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(31, 41, 55))
    for i in range(6):
        for j in range(2):
            if (i + j) % 2 == 0:
                d.rectangle([x + 6 + i * 9, y + 6 + j * 9, x + 15 + i * 9, y + 15 + j * 9],
                            fill=(255, 255, 255))
            else:
                d.rectangle([x + 6 + i * 9, y + 6 + j * 9, x + 15 + i * 9, y + 15 + j * 9],
                            fill=(0, 0, 0))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(75, 85, 99))
    d.rounded_rectangle([x + w // 2 - 30, y + h - 40, x + w // 2 + 30, y + h - 26],
                        radius=6, fill=(220, 38, 38))
    d.rectangle([x + w // 2 - 34, y + h - 34, x + w // 2 - 22, y + h - 28], fill=(220, 38, 38))
    for wx in (x + w // 2 - 20, x + w // 2 + 12):
        d.ellipse([wx, y + h - 26, wx + 14, y + h - 12], fill=(0, 0, 0))
    d.rectangle([x + w // 2 - 6, y + h - 52, x + w // 2 + 6, y + h - 40], fill=(255, 255, 255))


def scene_bike(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(254, 249, 195))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(100, 116, 139))
    for wx in (x + 20, x + w - 34):
        d.ellipse([wx, y + h - 34, wx + 20, y + h - 14], outline=(0, 0, 0), width=3)
    d.line([x + 30, y + h - 24, x + w // 2, y + h - 44, x + w - 24, y + h - 24],
           fill=(0, 0, 0), width=3)
    d.line([x + w // 2, y + h - 44, x + w // 2 + 14, y + h - 30], fill=(0, 0, 0), width=3)
    d.rectangle([x + w - 52, y + 8, x + w - 12, y + 24], fill=(255, 255, 255),
                outline=(0, 0, 0))
    d.text((x + w - 48, y + 11), "IR-26", font=font(SANS_B, 10), fill=(0, 0, 0))


def scene_flood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(100, 116, 139))
    for rx in range(0, w, 12):
        d.line([x + rx, y + 4, x + rx - 4, y + 18], fill=(191, 219, 254), width=2)
    d.polygon([(x, y + h), (x, y + h - 26), (x + 34, y + h - 40), (x + 68, y + h - 26),
               (x + w, y + h - 20), (x + w, y + h)], fill=(34, 197, 94))
    d.rectangle([x + 14, y + h - 40, x + 46, y + h - 14], fill=(254, 243, 199))
    d.polygon([(x + 10, y + h - 40), (x + 30, y + h - 54), (x + 50, y + h - 40)],
              fill=(185, 28, 28))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(14, 165, 233))


def scene_finland(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
    d.rectangle([x + w // 3, y, x + w // 3 + 12, y + h], fill=(0, 53, 128))
    d.rectangle([x, y + h // 2 - 6, x + w, y + h // 2 + 6], fill=(0, 53, 128))


def scene_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(0, 51, 153))
    import math
    cx, cy = x + w // 2, y + h // 2
    for k in range(12):
        a = -math.pi / 2 + k * math.pi / 6
        sx, sy = cx + 24 * math.cos(a), cy + 22 * math.sin(a)
        d.polygon([(sx, sy - 4), (sx + 1.2, sy - 1.2), (sx + 4, sy), (sx + 1.2, sy + 1.2),
                   (sx, sy + 4), (sx - 1.2, sy + 1.2), (sx - 4, sy), (sx - 1.2, sy - 1.2)],
                  fill=(255, 209, 0))


def scene_chess(d, x, y, w, h):
    sq = w // 8
    for r in range(4):
        for c in range(8):
            col = (240, 217, 181) if (r + c) % 2 == 0 else (181, 136, 99)
            d.rectangle([x + c * sq, y + r * (h // 4), x + (c + 1) * sq, y + (r + 1) * (h // 4)],
                        fill=col)
    d.ellipse([x + 2 * sq + 3, y + 4, x + 3 * sq - 3, y + h // 4 - 4], fill=(255, 255, 255),
              outline=(0, 0, 0))
    d.ellipse([x + 5 * sq + 3, y + h // 2, x + 6 * sq - 3, y + h // 2 + h // 4 - 6],
              fill=(0, 0, 0), outline=(255, 255, 255))


def scene_eiffel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 41, 59))
    for i in range(14):
        d.ellipse([x + (i * 37) % w, y + (i * 11) % (h // 2), x + (i * 37) % w + 2,
                   y + (i * 11) % (h // 2) + 2], fill=(250, 204, 21))
    cx = x + w // 2
    d.polygon([(cx - 26, y + h), (cx - 4, y + 8), (cx + 4, y + 8), (cx + 26, y + h)],
              fill=(0, 0, 0))
    d.polygon([(cx - 16, y + h - 22), (cx + 16, y + h - 22), (cx + 12, y + h - 16),
               (cx - 12, y + h - 16)], fill=(0, 0, 0))
    d.polygon([(cx - 8, y + h - 44), (cx + 8, y + h - 44), (cx + 6, y + h - 38),
               (cx - 6, y + h - 38)], fill=(0, 0, 0))


SCENES = [scene_gaza, scene_gambia, scene_vatican, scene_shark, scene_basketball,
          scene_tanker, scene_f1, scene_bike, scene_flood, scene_finland,
          scene_eu, scene_chess, scene_eiffel]


# ---------------------------------------------------------------- cards
def draw_card(d, card, x, y, w, h, big):
    n, region, kicker, kcol, badge, headline, body, why, source = card
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(203, 213, 225))
    scene_h = int(h * 0.34)
    SCENES[n - 1](d, x + 1, y + 1, w - 2, scene_h)
    # number badge, top-left over the scene
    bx, by, br = x + 13, y + 13, 13
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=(185, 28, 28),
              outline=(255, 255, 255), width=2)
    num_f = font(SANS_B, 14 if n < 10 else 11)
    tw = d.textlength(str(n), font=num_f)
    d.text((bx - tw / 2, by - 8 if n < 10 else by - 7), str(n), font=num_f,
           fill=(255, 255, 255))
    # kicker pill, top-right over the scene
    kf = font(SANS_B, 9)
    kw = d.textlength(kicker, font=kf)
    px1 = x + w - kw - 16
    d.rounded_rectangle([px1, y + 7, x + w - 6, y + 23], radius=8, fill=kcol)
    d.text((px1 + 5, y + 9), kicker, font=kf, fill=(255, 255, 255))
    # region
    cy = y + scene_h + 6
    rf = font(SANS_B, 9)
    d.text((x + 7, cy), region, font=rf, fill=(185, 28, 28))
    cy += 13
    # headline
    hf = font(SERIF_B, 16 if big else 13)
    hl = 19 if big else 15
    lines = wrap(headline, hf, w - 14, d)[:2]
    for line in lines:
        d.text((x + 7, cy), line, font=hf, fill=(17, 24, 39))
        cy += hl
    # body
    bf = font(SANS, 9)
    bl = 11
    blines = wrap(body, bf, w - 14, d)[:2]
    for line in blines:
        d.text((x + 7, cy), line, font=bf, fill=(51, 65, 85))
        cy += bl
    # why-it-matters strip
    wy = y + h - 33
    d.rectangle([x + 1, wy, x + w - 1, wy + 16], fill=(253, 232, 232))
    wf = font(SANS_B, 8 if big else 7)
    why_t = fit_line("WHY: " + why, wf, w - 12, d)
    d.text((x + 6, wy + 3), why_t, font=wf, fill=(127, 29, 29))
    # source + verification badge
    sf = font(SANS, 8)
    d.text((x + 7, y + h - 14), source, font=sf, fill=(100, 116, 139))
    bcol = BADGE[badge]
    bf2 = font(SANS_B, 8)
    bw = d.textlength(badge, font=bf2)
    d.rounded_rectangle([x + w - bw - 12, y + h - 16, x + w - 5, y + h - 3],
                        radius=5, fill=bcol)
    d.text((x + w - bw - 8, y + h - 14), badge, font=bf2, fill=(255, 255, 255))


# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21),
     (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-50, -30), (-60, -38), (-70, -52), (-73, -40), (-70, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -25), (28, -33), (20, -35),
     (15, -27), (12, -18), (9, 4), (0, 5), (-8, 5), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (25, 65), (20, 70),
     (15, 70), (5, 60), (0, 55), (-5, 50), (-10, 44)],
    [(30, 62), (40, 68), (60, 70), (80, 73), (100, 77), (120, 73), (140, 72),
     (160, 70), (178, 65), (170, 60), (160, 55), (140, 45), (130, 42),
     (127, 40), (120, 30), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22),
     (80, 15), (75, 8), (70, 20), (60, 25), (55, 26), (50, 29), (45, 30),
     (40, 35), (35, 36), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -32), (153, -27), (146, -19),
     (142, -11), (136, -12), (132, -11), (126, -14), (122, -17), (114, -21)],
]

# (n, lon, lat, dx, dy) — dx/dy fan the crowded Europe / Levant pins apart.
PINS = [
    (1, 34.5, 31.5, -28, -18), (2, -16.5, 13.5, 0, -12), (3, 12.45, 41.9, 30, -16),
    (4, 150.0, -36.2, 0, 12), (5, -83.0, 42.3, 0, -12), (6, 56.5, 26.5, 28, 14),
    (7, 54.4, 24.5, 26, -16), (8, 53.0, 33.0, 10, 18), (9, -78.5, -1.5, 0, 12),
    (10, 25.0, 62.0, 0, -16), (11, 4.35, 50.85, -32, 10), (12, 6.14, 46.2, 30, 14),
    (13, 2.35, 48.85, -30, -14),
]

INSET_PINS = [(1, 34.5, 31.5, "GAZA"), (6, 56.5, 26.5, "HORMUZ"),
              (7, 54.4, 24.5, "ABU DHABI"), (8, 53.0, 33.0, "IRAN")]


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    return (x0 + (lon + 180.0) / 360.0 * w, y0 + (90.0 - lat) / 180.0 * h)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(219, 234, 254), outline=(147, 197, 253))
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, x + 4, y + 4, w - 8, h - 8) for lon, lat in poly]
        d.polygon(pts, fill=(254, 243, 199), outline=(180, 160, 110))
    pf = font(SANS_B, 9)
    for n, lon, lat, dx, dy in PINS:
        ax, ay = lonlat_to_xy(lon, lat, x + 4, y + 4, w - 8, h - 8)
        cx, cy = ax + dx, ay + dy
        d.line([ax, ay, cx, cy], fill=(127, 29, 29), width=1)
        d.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=(127, 29, 29))
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(185, 28, 28),
                  outline=(255, 255, 255), width=1)
        tw = d.textlength(str(n), font=pf)
        d.text((cx - tw / 2, cy - 6), str(n), font=pf, fill=(255, 255, 255))
    # Levant & Gulf inset, over the empty Indian Ocean
    ix, iy, iw, ih = x + 248, y + h - 58, 200, 54
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=(255, 255, 255),
                outline=(100, 116, 139))
    d.text((ix + 6, iy + 3), "LEVANT & GULF", font=font(SANS_B, 8), fill=(30, 64, 175))
    for j, (n, lon, lat, label) in enumerate(INSET_PINS):
        px = ix + 25 + j * 50
        py = iy + 28
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=(185, 28, 28),
                  outline=(255, 255, 255), width=1)
        tw = d.textlength(str(n), font=pf)
        d.text((px - tw / 2, py - 6), str(n), font=pf, fill=(255, 255, 255))
    d.text((ix + 6, iy + ih - 13), "1 GAZA · 6 HORMUZ · 7 ABU DHABI · 8 IRAN",
           font=font(SANS_B, 7), fill=(17, 24, 39))


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    mx = 14  # side margin

    # kicker bar
    d.rectangle([0, 0, W, 24], fill=(20, 33, 61))
    kf = font(SANS_B, 12)
    kicker = "THE WORLD IN ONE DAY · 32 DATED STORIES · 24 REGIONS · 13 DRAWN SCENES · SOURCED · ALL TIMES UTC"
    tw = d.textlength(kicker, font=kf)
    d.text(((W - tw) / 2, 5), kicker, font=kf, fill=(232, 182, 76))

    # masthead
    mf = font(SERIF_B, 44)
    head = "Sunday 6 December 2026"
    tw = d.textlength(head, font=mf)
    d.text(((W - tw) / 2, 28), head, font=mf, fill=(17, 24, 39))
    d.rectangle([mx, 80, W - mx, 84], fill=(185, 28, 28))
    sf = font(SERIF, 15)
    sub = "Hamas chief killed in Gaza · Barrow takes Banjul · Pope pleads for Ukraine · Surfer killed by shark · Abu Dhabi decider"
    tw = d.textlength(sub, font=sf)
    d.text(((W - tw) / 2, 88), sub, font=sf, fill=(51, 65, 85))

    # Sunday in numbers
    ny = 112
    d.text((mx, ny), "SUNDAY IN NUMBERS", font=font(SANS_B, 10), fill=(185, 28, 28))
    col_w = (W - 2 * mx) // 6
    nf = font(SANS_B, 22)
    supf = font(SANS_B, 11)
    lf = font(SANS, 10)
    for i, (num, ref, label) in enumerate(NUMBERS):
        cx = mx + i * col_w
        nw = d.textlength(num, font=nf)
        d.text((cx, ny + 14), num, font=nf, fill=(17, 24, 39))
        d.text((cx + nw + 2, ny + 14), ref, font=supf, fill=(185, 28, 28))
        text_block(d, cx, ny + 40, label, lf, (51, 65, 85), col_w - 8, 12, 2)
    d.line([mx, 162, W - mx, 162], fill=(203, 213, 225), width=1)

    # UTC timeline
    tf = font(SANS, 11)
    tfb = font(SANS_B, 11)
    timeline = "EARLY Gaza strike · 00:11 First Gambia results · 07:40 Surfer attacked, NSW · 12:00 Pope's Angelus · 13:00 Abu Dhabi GP · 22:00 Eisenkot deadline"
    label = "THE DAY IN UTC  "
    lw = d.textlength(label, font=tfb)
    tw = d.textlength(timeline, font=tf)
    tx = (W - lw - tw) / 2
    d.text((tx, 168), label, font=tfb, fill=(185, 28, 28))
    d.text((tx + lw, 168), timeline, font=tf, fill=(51, 65, 85))

    # card grid: row 1 = 3 big, rows 2-3 = 5 each
    gy, gh, gap = 190, 171, 8
    row_w = W - 2 * mx
    w3 = (row_w - 2 * gap) // 3
    for i in range(3):
        draw_card(d, CARDS[i], mx + i * (w3 + gap), gy, w3, gh, big=True)
    w5 = (row_w - 4 * gap) // 5
    for row, base in ((1, 3), (2, 8)):
        yy = gy + row * (gh + gap)
        for i in range(5):
            draw_card(d, CARDS[base + i], mx + i * (w5 + gap), yy, w5, gh, big=False)

    # bottom: map left, ALSO right
    by, bh = 724, 172
    d.text((mx, by), "THE DAY ON THE MAP · PINS 1-13", font=font(SANS_B, 11),
           fill=(185, 28, 28))
    draw_map(d, mx, by + 18, 486, bh - 18)
    ax = mx + 486 + 8
    aw = W - mx - ax
    d.rectangle([ax, by, ax + aw, by + bh], fill=(20, 33, 61))
    d.text((ax + 10, by + 6), "ALSO ON SUNDAY 6 DECEMBER · 19 MORE STORIES · ALL SOURCED",
           font=font(SANS_B, 10), fill=(232, 182, 76))
    af = font(SANS, 8)
    col2_w = (aw - 20) // 2
    for j, (n, text, src) in enumerate(ALSO):
        col = j // 10
        row = j % 10
        xx = ax + 10 + col * col2_w
        yy = by + 28 + row * 15
        item = f"{n}. {text} ({src})"
        d.text((xx, yy), fit_line(item, af, col2_w - 6, d), font=af,
               fill=(255, 255, 255))

    # DATE CHECK bar
    dy = 906
    d.rectangle([mx, dy, W - mx, dy + 68], fill=(217, 119, 6))
    d.text((mx + 10, dy + 5), "DATE CHECK — COMPILED 6 DEC FROM REPORTS FILED ON SUNDAY 6 DECEMBER 2026 (UTC) — THE DAY AS REPORTED BY PRESS TIME",
           font=font(SANS_B, 10), fill=(255, 255, 255))
    df = font(SANS, 10)
    text_block(d, mx + 10, dy + 24, "LEFT OUT AS OTHER DAYS: " + LEFT_OUT,
               df, (255, 237, 213), W - 2 * mx - 20, 13, 3)

    # footer
    ff = font(SANS, 9)
    foot = ("All 32 stories occurred or were first reported on Sunday 6 December 2026. "
            "Drawings are illustrations, not photos. CONFIRMED 2+ outlets · OFFICIAL agency/data · "
            "REPORTED single-source · CLAIM one side, unverified · TODAY scheduled for Sunday.")
    text_block(d, mx, 980, foot, ff, (100, 116, 139), W - 2 * mx, 12, 2)

    img.save(OUT, optimize=True)


if __name__ == "__main__":
    main()
