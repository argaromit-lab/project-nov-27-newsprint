"""Render the original Friday, 27 November 2026 editorial cover offline."""

from pathlib import Path
import math
import random

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "entry.png"
THUMB = Path(r"G:\kits\news-image-20261127-samples\edition-300.png")
S = 3
W, H = 1024, 1024
PAPER = "#F4F0E6"
WHITE = "#FFFCF4"
INK = "#18242C"
SECOND = "#42535A"
MUTED = "#697475"
RULE = "#CEC7B7"
NAVY = "#10263E"
NAVY2 = "#1C3C58"
RED = "#AD3B2F"
ORANGE = "#D78639"
GOLD = "#E9BE59"
GREEN = "#447561"
CYAN = "#70BBBA"
FONT_DIR = Path(r"C:\Windows\Fonts")


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = {
        "serif": ["georgia.ttf", "cambria.ttc", "times.ttf"],
        "serif_bold": ["georgiab.ttf", "cambriab.ttf", "timesbd.ttf"],
        "sans": ["arial.ttf", "segoeui.ttf", "tahoma.ttf"],
        "sans_bold": ["arialbd.ttf", "segoeuib.ttf", "tahomabd.ttf"],
        "condensed": ["arialn.ttf", "bahnschrift.ttf", "arial.ttf"],
    }[name]
    for candidate in candidates:
        path = FONT_DIR / candidate
        if path.exists():
            return ImageFont.truetype(str(path), size * S)
    return ImageFont.truetype("DejaVuSans.ttf", size * S)


canvas = Image.new("RGB", (W * S, H * S), PAPER)
d = ImageDraw.Draw(canvas)


def box(x0, y0, x1, y1, fill, radius=0, outline=None, width=1):
    coords = tuple(round(n * S) for n in (x0, y0, x1, y1))
    if radius:
        d.rounded_rectangle(coords, radius=radius * S, fill=fill, outline=outline, width=width * S)
    else:
        d.rectangle(coords, fill=fill, outline=outline, width=width * S)


def line(points, fill, width=1):
    d.line([(round(x * S), round(y * S)) for x, y in points], fill=fill, width=max(1, round(width * S)), joint="curve")


def poly(points, fill, outline=None, width=1):
    pts = [(round(x * S), round(y * S)) for x, y in points]
    d.polygon(pts, fill=fill)
    if outline:
        d.line(pts + [pts[0]], fill=outline, width=width * S, joint="curve")


def ellipse(x0, y0, x1, y1, fill, outline=None, width=1):
    d.ellipse(tuple(round(n * S) for n in (x0, y0, x1, y1)), fill=fill, outline=outline, width=width * S)


def arc(x0, y0, x1, y1, start, end, fill, width=1):
    d.arc(tuple(round(n * S) for n in (x0, y0, x1, y1)), start=start, end=end, fill=fill, width=width * S)


def text(x, y, value, font, fill=INK, anchor="lt", spacing=3):
    rows = value.split("\n")
    step = font.size + spacing * S
    for i, row in enumerate(rows):
        origin = (round(x * S), round(y * S) + i * step)
        bounds = d.textbbox(origin, row, font=font, anchor="lt" if len(rows) > 1 else anchor)
        # Keep even the last footer line comfortably inside the deliverable.
        if canvas.size == (W * S, H * S) and (
            bounds[0] < 12 * S or bounds[1] < 12 * S or
            bounds[2] > (W - 12) * S or bounds[3] > (H - 12) * S
        ):
            raise ValueError(f"Artwork text falls outside the 12-pixel safe area: {row!r} {bounds}")
        d.text(origin, row, font=font, fill=fill, anchor="lt" if len(rows) > 1 else anchor)


def fitted(value, family, size, max_width, floor=None):
    if floor is None:
        floor = min(size, 11)
    while size >= floor:
        f = load_font(family, size)
        if d.textlength(value, font=f) <= max_width * S:
            return f
        size -= 1
    return load_font(family, floor)


def wrap_words(value, font, max_width):
    result, current = [], ""
    for word in value.split():
        candidate = word if not current else current + " " + word
        if current and d.textlength(candidate, font=font) > max_width * S:
            result.append(current)
            current = word
        else:
            current = candidate
    if current:
        result.append(current)
    return result


def paragraph(x, y, value, family="sans", size=15, max_width=265, color=SECOND, leading=19, max_lines=3):
    f = load_font(family, size)
    rows = wrap_words(value, f, max_width)[:max_lines]
    text(x, y, "\n".join(rows), f, color, spacing=leading - size)
    return len(rows) * leading


def gradient(x0, y0, x1, y1, top, bottom):
    top_rgb = tuple(int(top[i : i + 2], 16) for i in (1, 3, 5))
    bot_rgb = tuple(int(bottom[i : i + 2], 16) for i in (1, 3, 5))
    y0p, y1p = round(y0 * S), round(y1 * S)
    height = max(1, y1p - y0p)
    xa, xb = round(x0 * S), round(x1 * S)
    for py in range(height):
        t = py / max(1, height - 1)
        rgb = tuple(round(a * (1 - t) + b * t) for a, b in zip(top_rgb, bot_rgb))
        line([(x0, y0 + py / S), (x1, y0 + py / S)], "#%02X%02X%02X" % rgb, 1 / S)


def label(x, y, title, fill=NAVY, color=WHITE, size=10, px=9, py=5):
    f = load_font("sans_bold", size)
    width = d.textlength(title, font=f) / S + 2 * px
    height = size + 2 * py + 2
    box(x, y, x + width, y + height, fill, radius=4)
    text(x + width / 2, y + height / 2, title, f, color, anchor="mm")
    return width


def draw_clipped_scene(scene, x, y, w, h):
    """Render a vector scene into its own image layer so no strokes can bleed."""
    global canvas, d
    outer, outer_draw = canvas, d
    scene_layer = Image.new("RGB", (round(w * S), round(h * S)), PAPER)
    canvas = scene_layer
    d = ImageDraw.Draw(scene_layer)
    try:
        scene(0, 0, w, h)
        outer.paste(scene_layer, (round(x * S), round(y * S)))
    finally:
        canvas, d = outer, outer_draw


def scene_kuwait(x, y, w, h):
    gradient(x, y, x + w, y + h, "#2D2025", "#7F382F")
    # Radar circles put the air-defense installation at the scene's center.
    for radius in (42, 69, 98):
        ellipse(x + 173 - radius, y + 49 - radius, x + 173 + radius, y + 49 + radius,
                None, "#7C6752", 1)
    line([(x + 173, y + 22), (x + 173, y + 93)], "#D0A66A", 2)
    line([(x + 147, y + 49), (x + 199, y + 49)], "#D0A66A", 2)
    # Distant dunes and lit perimeter buildings.
    poly([(x, y + 91), (x + 48, y + 79), (x + 108, y + 88), (x + 156, y + 75),
          (x + 211, y + 89), (x + w, y + 77), (x + w, y + h), (x, y + h)], "#552C2E")
    box(x, y + 104, x + w, y + h, "#27262A")
    for bx, bh in ((14, 35), (44, 25), (72, 43), (239, 32), (264, 45), (291, 28)):
        box(x + bx, y + h - bh - 7, x + bx + 20, y + h - 7, "#413338")
        for wy in range(y + h - bh - 1, y + h - 12, 11):
            box(x + bx + 4, wy, x + bx + 7, wy + 3, "#DCA759")
            box(x + bx + 13, wy, x + bx + 16, wy + 3, "#DCA759")
    # A small original drone silhouette; no flag is used as a proxy for a scene.
    dx, dy = x + 66, y + 42
    poly([(dx - 26, dy), (dx - 10, dy - 4), (dx - 4, dy - 10), (dx + 3, dy - 10),
          (dx + 11, dy - 3), (dx + 27, dy + 3), (dx + 11, dy + 4),
          (dx + 2, dy + 8), (dx - 2, dy + 5), (dx - 11, dy + 5)], "#F3E5C9")
    line([(dx - 2, dy + 1), (x + 111, y + 57), (x + 140, y + 65)], "#E4A050", 2)
    ellipse(x + 163, y + 39, x + 183, y + 59, "#F1BC65")
    ellipse(x + 168, y + 44, x + 178, y + 54, "#FFF0C2")
    # Sightline dots form a restrained, technical cartographic motif.
    for i in range(5):
        ellipse(x + 210 + i * 13, y + 40 + (i % 2) * 7, x + 213 + i * 13, y + 43 + (i % 2) * 7, "#D4AC77")


def scene_brussels(x, y, w, h):
    gradient(x, y, x + w, y + h, "#123D42", "#1D5260")
    # Night-blue parliamentary hall: twelve gold points, no real people's faces.
    cx, cy = x + w / 2, y + 61
    ellipse(cx - 79, cy - 34, cx + 79, cy + 45, "#173B42", "#5F9482", 2)
    ellipse(cx - 65, cy - 27, cx + 65, cy + 35, "#274F51", "#75A18B", 1)
    for i in range(12):
        angle = -math.pi / 2 + i * math.tau / 12
        sx, sy = cx + math.cos(angle) * 61, cy - 12 + math.sin(angle) * 26
        star(sx, sy, 4, GOLD)
    # A divided ledger on the council table conveys a negotiation, not an agreed deal.
    box(cx - 49, cy + 2, cx + 49, cy + 28, "#F1E6C8", radius=3)
    line([(cx, cy + 4), (cx, cy + 26)], "#A39C85", 1)
    text(cx - 25, cy + 15, "27–34", load_font("sans_bold", 8), NAVY, anchor="mm")
    text(cx + 23, cy + 15, "€", load_font("serif_bold", 15), RED, anchor="mm")
    # Empty chairs around the circular table.
    for i in range(7):
        a = -math.pi / 2 + i * math.tau / 7
        px, py = cx + math.cos(a) * 89, cy + math.sin(a) * 37
        box(px - 9, py - 9, px + 9, py + 9, "#D2B472", radius=4)
        box(px - 12, py + 5, px + 12, py + 11, "#92754E", radius=3)
    # Closed book, gilt rules, and a visible unfilled appropriation mark.
    box(x + 22, y + 111, x + 93, y + 131, "#BB7140", radius=2)
    line([(x + 31, y + 117), (x + 82, y + 117)], "#E7CC8F", 1)
    line([(x + 31, y + 123), (x + 73, y + 123)], "#E7CC8F", 1)
    box(x + 105, y + 112, x + 115, y + 133, "#E6DBBB", radius=1)
    line([(x + 276, y + 107), (x + 297, y + 131)], "#C76851", 3)
    line([(x + 297, y + 107), (x + 276, y + 131)], "#C76851", 3)
    line([(x + 24, y + 98), (x + w - 24, y + 98)], "#87A99A", 1)


def scene_new_york(x, y, w, h):
    gradient(x, y, x + w, y + h, "#27364B", "#526679")
    # Wind-driven cloud layers.
    for cx, cy, rx, ry, col in ((34, 35, 62, 23, "#222D42"), (133, 24, 74, 29, "#29364D"),
                                (244, 39, 73, 25, "#273447"), (309, 31, 47, 24, "#344254")):
        ellipse(x + cx - rx, y + cy - ry, x + cx + rx, y + cy + ry, col)
    # Layered New York skyline silhouettes.
    for bx, bw, bh, col in ((5, 35, 64, "#26364A"), (43, 24, 86, "#33455B"),
                             (77, 39, 72, "#26384D"), (121, 29, 100, "#33465D"),
                             (154, 44, 72, "#26394C"), (203, 24, 108, "#33465C"),
                             (233, 35, 83, "#28394E"), (275, 39, 94, "#32465B"),
                             (321, 25, 66, "#27394C")):
        floor = y + h - 19
        box(x + bx, floor - bh, x + bx + bw, floor, col)
        if bh > 90:
            poly([(x + bx + bw / 2, floor - bh - 14), (x + bx + bw / 2 - 7, floor - bh + 3),
                  (x + bx + bw / 2 + 7, floor - bh + 3)], col)
        for wy in range(floor - bh + 8, floor - 8, 13):
            for wx in range(x + bx + 5, x + bx + bw - 4, 10):
                box(wx, wy, wx + 3, wy + 5, "#D2AC72" if (wx + wy) % 3 else "#91AAB1")
    # A pale fork of lightning catches the eastern edge of the skyline.
    poly([(x + 271, y + 48), (x + 257, y + 76), (x + 271, y + 73),
          (x + 260, y + 96), (x + 286, y + 65), (x + 274, y + 68)], "#F1C663")
    # Wind and visible rain lines, deliberately kept behind the floodwater.
    for i in range(13):
        rx = x + 8 + i * 27
        ry = y + 42 + (i * 19) % 51
        line([(rx, ry), (rx - 10, ry + 16)], "#9AADB0", 1)
    # Water and reflected city lights bring the foreground forward.
    poly([(x, y + h - 32), (x + 48, y + h - 43), (x + 111, y + h - 34),
          (x + 184, y + h - 45), (x + 246, y + h - 33), (x + w, y + h - 39),
          (x + w, y + h), (x, y + h)], "#24546B")
    for i in range(13):
        xx = x + 9 + i * 25
        yy = y + h - 22 - (i * 7) % 10
        line([(xx, yy), (xx + 16, yy)], "#79ABB0", 1)
    # A power mast and two sagging storm cables.
    line([(x + 26, y + 70), (x + 26, y + 122)], "#DDDED1", 2)
    line([(x + 15, y + 78), (x + 38, y + 78)], "#DDDED1", 2)
    line([(x + 7, y + 81), (x + 27, y + 93), (x + 49, y + 81)], "#E3C885", 1)


def scene_market(x, y, w, h):
    gradient(x, y, x + w, y + h, "#172C43", "#264C5B")
    # A compact market chart that stays within the secondary-card viewport.
    line([(x + 7, y + 73), (x + w - 7, y + 73)], "#69808A", 1)
    points = []
    for i, (px, height) in enumerate(zip((12, 28, 44, 60, 76, 92, 104), (19, 28, 24, 40, 34, 56, 67))):
        py = y + 71 - height
        color = "#D08350" if i < 2 else "#6CB58F"
        line([(x + px + 5, py - 5), (x + px + 5, y + 73)], "#E8C873", 1)
        box(x + px, py, x + px + 10, y + 72, color, radius=2)
        points.append((x + px + 5, py - 5))
    line(points, "#A4DBC1", 1)
    ellipse(x + 97, y + 1, x + 103, y + 7, GOLD)
    line([(x + 94, y + 16), (x + 101, y + 7), (x + 108, y + 8)], GOLD, 1)


def scene_wellington(x, y, w, h):
    gradient(x, y, x + w, y + h, "#1B4550", "#58857C")
    # Compact Beehive silhouette above the harbour, with a 65-seat balance.
    base = y + 77
    poly([(x + 39, base), (x + 47, y + 52), (x + 66, y + 52),
          (x + 73, base)], "#D6C08A")
    for cy, rx, ry in ((y + 40, 14, 6), (y + 49, 19, 7), (y + 58, 23, 7), (y + 68, 27, 6)):
        ellipse(x + 56 - rx, cy - ry, x + 56 + rx, cy + ry, "#DCC995")
        line([(x + 56 - rx + 3, cy), (x + 56 + rx - 3, cy)], "#A69875", 1)
    box(x + 53, y + 31, x + 60, y + 37, "#DFC990", radius=2)
    box(x + 51, base - 2, x + 61, y + 86, "#213A47")
    for i in range(5):
        ellipse(x + 10 + i * 19, y + 82, x + 14 + i * 19, y + 86, "#DBCFAC")
    # Paired seat counts frame the graphic; the majority threshold stays 66.
    text(x + 9, y + 10, "65", load_font("serif_bold", 17), "#FFE5A2")
    text(x + 85, y + 10, "66 NEEDED", load_font("sans_bold", 7), "#FFF7E2")
    line([(x + 8, y + 31), (x + 37, y + 31)], "#F2C35D", 2)
    line([(x + 80, y + 31), (x + 104, y + 31)], "#EFE7D2", 1)


def star(cx, cy, radius, color):
    pts = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        r = radius if i % 2 == 0 else radius * 0.43
        pts.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    poly(pts, color)


def render_cover():
    # Fine paper grain, fixed seed: every render is identical.
    randomizer = random.Random(27112026)
    for _ in range(2200):
        px, py = randomizer.randrange(18, 1007), randomizer.randrange(16, 1008)
        color = "#EAE4D8" if randomizer.randrange(3) else "#F9F6EF"
        box(px, py, px + 1, py + 1, color)

    # An independent broadsheet masthead, not the copied silhouette of a rival.
    line([(37, 24), (987, 24)], INK, 2)
    text(40, 32, "FIELDNOTES", load_font("serif_bold", 20), INK)
    text(219, 41, "WORLD EDITION     /     FRIDAY, NO. 327", load_font("sans_bold", 9), MUTED)
    text(985, 41, "THE DAY IN FIVE PLACES", load_font("sans_bold", 9), RED, anchor="rt")
    line([(37, 61), (987, 61)], INK, 1)
    date = "FRIDAY, 27 NOVEMBER 2026"
    date_font = fitted(date, "serif_bold", 59, 945)
    text(38, 71, date, date_font, INK)
    text(41, 144, "A contested drone strike. No EU budget deal. An unexpected market surge.",
         fitted("A contested drone strike. No EU budget deal. An unexpected market surge.", "serif", 21, 900), SECOND)
    # Geographic bar: regions, not invented clock times.
    line([(38, 178), (986, 178)], RULE, 1)
    regions = [("MIDDLE EAST", RED), ("EUROPE", GREEN), ("EAST ASIA", "#A76438"),
               ("AMERICAS", "#425F77"), ("OCEANIA", "#507567")]
    rx = 43
    for name, col in regions:
        rx += label(rx, 185, name, col, WHITE, 9, 9, 4) + 12
    text(982, 194, "ONE DAY   /   ALL TIMES UTC", load_font("sans_bold", 9), MUTED, anchor="rt")

    # Four high-signal facts; each labels its subject and its units.
    my, mh = 216, 82
    box(38, my, 986, my + mh, NAVY, radius=4)
    metrics = [
        ("02", "ITALIAN TECHNICIANS", "KILLED IN KUWAIT", GOLD),
        ("€45bn", "PROPOSED UKRAINE", "LOAN · NO DEAL", "#F6EBD1"),
        ("800k+", "US CUSTOMERS", "WITHOUT POWER", "#F0C477"),
        ("65 / 130", "NZ GOVERNING BLOC", "66 NEEDED TO GOVERN", "#97D5C0"),
    ]
    cellw = (948 - 3) / 4
    for i, (big, small1, small2, accent) in enumerate(metrics):
        mx = 49 + i * cellw
        if i:
            line([(mx - 11, my + 14), (mx - 11, my + mh - 14)], "#4B6072", 1)
        text(mx, my + 13, big, fitted(big, "serif_bold", 33 if len(big) < 6 else 25, 180), accent)
        text(mx, my + 54, small1, fitted(small1, "sans_bold", 10, 195), "#EFF1E9")
        text(mx, my + 68, small2, fitted(small2, "sans_bold", 9, 195), "#B9C7C6")

    # A newsroom desk above three scenes: attribution changes with each story.
    text(40, 312, "THE LEADS", load_font("sans_bold", 11), INK)
    text(986, 312, "DRAWN ORIGINALS   /   REPORTS, NOT RECONSTRUCTIONS", load_font("sans_bold", 9), MUTED, anchor="rt")
    line([(39, 328), (985, 328)], INK, 1)
    x_positions, card_w, card_y, card_h = (39, 362, 685), 300, 337, 346
    stories = [
        {"place": "01  KUWAIT   ·   MIDDLE EAST", "title": "DRONE KILLS TWO ITALIANS",
         "summary": "Two technicians died at an air-defence site. Kuwait blamed Iran; Tehran denied involvement.",
         "source": "AL JAZEERA  /  NOV 27", "badge": "ATTRIBUTION DISPUTED", "color": RED, "scene": scene_kuwait},
        {"place": "02  BRUSSELS   ·   EUROPE", "title": "EU BUDGET TALKS END WITHOUT A DEAL",
         "summary": "After 12+ hours, leaders left the 2028–34 budget unresolved; a €45bn Ukraine loan hangs in limbo.",
         "source": "ASSOCIATED PRESS  /  PBS", "badge": "AP REPORT", "color": GREEN, "scene": scene_brussels},
        {"place": "03  US EAST COAST   ·   AMERICAS", "title": "THANKSGIVING STORM KEEPS POWER OUT",
         "summary": "The nationwide outage count topped 800,000 customers on Friday morning. The storm began on Thanksgiving.",
         "source": "POWEROUTAGE.US  /  NOV 27", "badge": "TIME-STAMPED COUNT", "color": "#425F77", "scene": scene_new_york},
    ]
    for i, (x, story) in enumerate(zip(x_positions, stories)):
        y = card_y
        box(x, y, x + card_w, y + card_h, WHITE, radius=5, outline=RULE, width=1)
        text(x + 13, y + 11, story["place"], fitted(story["place"], "sans_bold", 9, 274), story["color"])
        sx, sy, sw, sh = x + 1, y + 34, card_w - 2, 129
        draw_clipped_scene(story["scene"], sx, sy, sw, sh)
        # Bespoke high contrast number mark, tied to the pictured city.
        ellipse(sx + 12, sy + 10, sx + 37, sy + 35, story["color"])
        text(sx + 24.5, sy + 22, str(i + 1), load_font("sans_bold", 11), WHITE, anchor="mm")
        headline = load_font("serif_bold", 23)
        title_lines = wrap_words(story["title"], headline, card_w - 26)
        while len(title_lines) > 2 and headline.size > 18 * S:
            headline = load_font("serif_bold", max(18, headline.size // S - 1))
            title_lines = wrap_words(story["title"], headline, card_w - 26)
        text(x + 13, y + 174, "\n".join(title_lines[:2]), headline, INK, spacing=2)
        summary_y = y + 229
        paragraph(x + 13, summary_y, story["summary"], size=13, max_width=273, color=SECOND, leading=16, max_lines=3)
        line([(x + 13, y + 299), (x + card_w - 13, y + 299)], RULE, 1)
        text(x + 13, y + 309, story["source"], fitted(story["source"], "sans_bold", 8, 160), MUTED)
        labw = d.textlength(story["badge"], font=load_font("sans_bold", 8)) / S + 14
        box(x + card_w - 13 - labw, y + 305, x + card_w - 13, y + 328, story["color"], radius=3)
        text(x + card_w - 13 - labw / 2, y + 316, story["badge"], fitted(story["badge"], "sans_bold", 8, labw - 6), WHITE, anchor="mm")

    # A low, even dispatch row preserves breadth without shrinking the leads.
    text(40, 695, "ALSO ON FRIDAY", load_font("sans_bold", 11), INK)
    text(984, 695, "MARKETS   /   OFFICIAL COUNT   /   UTC-RECORDED WEATHER", load_font("sans_bold", 8), MUTED, anchor="rt")
    line([(39, 710), (985, 710)], INK, 1)
    small_x = (39, 362, 685)
    briefs = [
        {"place": "SHANGHAI   ·   EAST ASIA", "metric": "4.2%", "color": "#AE7040",
         "title": "THE COMPOSITE'S BIGGEST GAIN SINCE 2024",
         "summary": "China’s Shanghai Composite closed up 4.2%; Reuters reports this was its biggest one-day rise since Oct. 2024.",
         "source": "REUTERS   /   27 NOV", "draw": scene_market},
        {"place": "WELLINGTON   ·   OCEANIA", "metric": "65 / 130", "color": GREEN,
         "title": "NEW ZEALAND'S FINAL COUNT CHANGES THE MATH",
         "summary": "The Electoral Commission's Friday count left the governing bloc one seat short of the 66-seat majority.",
         "source": "ELECTORAL COMMISSION   /   RNZ", "draw": scene_wellington},
        {"place": "THE DAY CHECK   ·   FIVE REGIONS", "metric": "27 NOV", "color": NAVY,
         "title": "YESTERDAY'S ALERTS STAY YESTERDAY'S",
         "summary": "Kyiv's power-grid warning and the Hormuz mine account were first reported on 26 Nov; both are excluded.",
         "source": "AP + REUTERS  /  FIRST-PUBLISHED 26 NOV", "draw": None},
    ]
    for i, (x, story) in enumerate(zip(small_x, briefs)):
        y, h = 718, 132
        box(x, y, x + card_w, y + h, WHITE, radius=4, outline=RULE)
        text(x + 12, y + 9, story["place"], fitted(story["place"], "sans_bold", 8, 275), story["color"])
        # Two original data vignettes; the third panel uses a clear published-date rule.
        vx, vy, vw, vh = x + 11, y + 29, 111, 88
        if story["draw"]:
            draw_clipped_scene(story["draw"], vx, vy, vw, vh)
            box(vx + 4, vy + 4, vx + 48, vy + 24, story["color"], radius=3)
            text(vx + 26, vy + 14, story["metric"], fitted(story["metric"], "sans_bold", 10, 39), WHITE, anchor="mm")
        else:
            box(vx, vy, vx + vw, vy + vh, NAVY, radius=3)
            text(vx + 9, vy + 7, "FIRST\nREPORTED", load_font("sans_bold", 9), "#F2D58D", spacing=4)
            line([(vx + 9, vy + 44), (vx + vw - 8, vy + 44)], "#607587", 1)
            text(vx + 9, vy + 51, "26 NOV", load_font("serif_bold", 19), WHITE)
            text(vx + 9, vy + 74, "OUT OF SCOPE", load_font("sans_bold", 8), "#C8D5D2")
        tx = x + 133
        title_font = fitted(story["title"], "serif_bold", 13, 154, 11)
        title_lines = wrap_words(story["title"], title_font, 154)
        text(tx, y + 30, "\n".join(title_lines[:3]), title_font, INK, spacing=1)
        paragraph(tx, y + 76, story["summary"], size=9, max_width=154, color=SECOND, leading=11, max_lines=3)
        text(tx, y + 117, story["source"], fitted(story["source"], "sans_bold", 7, 154), MUTED)

    # A geography key anchors the illustrated stories to the actual world.
    map_y = 854
    box(39, map_y, 985, map_y + 84, NAVY, radius=4)
    text(52, map_y + 11, "FIVE PLACES", load_font("sans_bold", 9), "#E8CC8B")
    text(52, map_y + 30, "ONE FRIDAY", load_font("serif_bold", 20), WHITE)
    text(52, map_y + 57, "PIN NUMBERS MATCH THE DATELINE", load_font("sans_bold", 7), "#BBCAC6")
    # Minimal projected continents, drawn in original ink-green map forms.
    ox, oy = 284, map_y + 15
    shapes = [
        [(1, 15), (19, 8), (40, 11), (53, 17), (70, 20), (75, 28), (60, 34), (52, 42),
         (47, 58), (38, 67), (30, 55), (25, 43), (17, 37), (12, 27)],
        [(61, 18), (78, 10), (100, 12), (116, 20), (114, 31), (96, 35), (88, 45), (84, 61),
         (69, 67), (64, 53), (71, 38)],
        [(113, 12), (137, 8), (154, 12), (175, 9), (195, 14), (214, 23), (224, 28), (211, 36),
         (195, 39), (185, 48), (171, 48), (164, 61), (152, 56), (140, 44), (131, 32), (117, 31)],
        [(122, 43), (145, 46), (158, 56), (154, 71), (143, 73), (131, 65)],
        [(193, 57), (210, 52), (223, 58), (220, 64), (205, 65)],
    ]
    for points in shapes:
        poly([(ox + px * 2.05, oy + py * 0.82) for px, py in points], "#548271")
    # Story pins on a visibly legible legend, not deceptive route or live tracking.
    pins = [
        (ox + 140, oy + 32, "01", RED),
        (ox + 100, oy + 22, "02", GREEN),
        (ox + 403, oy + 28, "03", "#C58C45"),
        (ox + 77, oy + 35, "04", "#63809A"),
        (ox + 419, oy + 58, "05", "#6EBDA8"),
    ]
    for px, py, n, color in pins:
        ellipse(px - 7, py - 7, px + 7, py + 7, color, WHITE, 1)
        text(px, py, str(int(n)), load_font("sans_bold", 6), WHITE, anchor="mm")
    legends = [("01 KUWAIT", RED), ("02 BRUSSELS", GREEN), ("03 SHANGHAI", "#C58C45"),
               ("04 EAST COAST", "#8298AE"), ("05 WELLINGTON", "#6EBDA8")]
    lx, ly = 744, map_y + 12
    for i, (name, color) in enumerate(legends):
        col = i % 2
        row = i // 2
        cx, cy = lx + col * 116, ly + row * 22
        ellipse(cx, cy + 2, cx + 8, cy + 10, color)
        text(cx + 13, cy, name, fitted(name, "sans_bold", 7, 100), "#F5F0E4")

    # The exclusion strip names specific earlier reports and their publication day.
    fy = 951
    box(39, fy, 985, 1009, "#E9E1D1", radius=3)
    box(39, fy, 127, 1009, RED, radius=3)
    text(51, fy + 9, "DATE", load_font("sans_bold", 10), WHITE)
    text(51, fy + 23, "CHECK", load_font("sans_bold", 10), WHITE)
    text(139, fy + 8, "Earlier news excluded from today's picture", load_font("sans_bold", 9), INK)
    date_exclusions = "Kyiv grid warning · 26 NOV     |     Hormuz mine claim · 26 NOV     |     Macy’s parade move · 25 NOV"
    text(139, fy + 25, date_exclusions, fitted(date_exclusions, "sans", 9, 834), SECOND)
    sources_line = "SOURCES: ASSOCIATED PRESS  ·  REUTERS  ·  RNZ  ·  AL JAZEERA  ·  POWEROUTAGE.US"
    text(139, 991, sources_line, fitted(sources_line, "sans_bold", 7, 834), MUTED)

    # High-resolution resampling preserves the small print and hand-inked map.
    final = canvas.resize((W, H), Image.Resampling.LANCZOS)
    # A fixed, adaptive palette gives a compact and byte-stable PNG.
    final = final.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    final.save(OUT, format="PNG", optimize=True, compress_level=9)
    try:
        thumb = final.resize((300, 300), Image.Resampling.LANCZOS)
        thumb.save(THUMB, format="PNG", optimize=True, compress_level=9)
    except OSError:
        pass

    with Image.open(OUT) as check:
        check.verify()
    with Image.open(OUT) as check:
        if check.size != (1024, 1024) or OUT.stat().st_size > 1_048_576:
            raise SystemExit("Rendered PNG fails the competition image limits.")
    print(f"Wrote {OUT.name}: 1024x1024, {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    render_cover()
