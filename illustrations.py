"""Original, story-specific vector scenes for the Friday news edition.

Bars encode only the stated final counts and closing changes. Buildings,
people and vessels are symbolic drawings, never evidence of an incident.
"""
from __future__ import annotations

import math

NAVY, GREEN, RED = "#0B1F33", "#0B3B2E", "#4A1216"
GOLD, WHITE, MINT = "#F2CC78", "#FFFCF5", "#9DD9B8"
SAND, SEA, STEEL = "#DECAA0", "#15485A", "#4D7182"


def building(d, x, ground, width, height, color=STEEL):
    d.rect(x, ground - height, width, height, color)
    for column in range(5, int(width) - 3, 10):
        for row in range(8, int(height) - 4, 15):
            d.rect(x + column, ground - height + row, 3, 5, SAND)


def flag(d, x, y, country, scale=1):
    width, height = 42 * scale, 26 * scale
    if country == "ua":
        d.rect(x, y, width, height / 2, "#4290BF")
        d.rect(x, y + height / 2, width, height / 2, GOLD)
    elif country == "jp":
        d.rect(x, y, width, height, WHITE)
        d.circle(x + width / 2, y + height / 2, 7 * scale, "#B94444")
    elif country == "in":
        for i, color in enumerate(("#DD9258", WHITE, "#5C9E76")):
            d.rect(x, y + i * height / 3, width, height / 3, color)
        d.circle(x + width / 2, y + height / 2, 3 * scale, NAVY)
    elif country == "us":
        for row in range(7):
            d.rect(x, y + row * height / 7, width, height / 7,
                   "#B75254" if row % 2 == 0 else WHITE)
        d.rect(x, y, width * .44, height * .57, "#2D5278")
        for row in range(2):
            for column in range(3):
                d.circle(x + (4 + column * 5) * scale, y + (4 + row * 6) * scale, scale, WHITE)


def beehive(d, x, ground, scale=1):
    d.rect(x - 102 * scale, ground - 5 * scale, 204 * scale, 9 * scale, "#38735A")
    for half_width, level in ((82, 25), (76, 48), (65, 71), (53, 94), (37, 117)):
        y = ground - level * scale
        d.rect(x - half_width * scale, y, half_width * 2 * scale, 22 * scale, SAND)
        d.ellipse(x, y, half_width * scale, 7 * scale, "#F3E5BD")
        for offset in range(-half_width + 7, half_width - 4, 13):
            d.rect(x + offset * scale, y + 5 * scale, 3 * scale, 11 * scale, "#8F805B")
    d.rect(x - 10 * scale, ground - 139 * scale, 20 * scale, 14 * scale, GOLD)
    d.line([(x, ground - 139 * scale), (x, ground - 169 * scale)], WHITE, 2)
    d.polygon([(x, ground - 168 * scale), (x + 31 * scale, ground - 160 * scale),
               (x, ground - 153 * scale)], "#5C88AE")


def exchange(d, x, ground, width=238):
    d.rect(x - 12, ground - 3, width + 24, 9, SAND)
    d.rect(x, ground - 91, width, 10, "#B6A477")
    for i in range(7):
        px = x + 13 + i * (width - 37) / 6
        d.rect(px, ground - 81, 13, 75, "#EFE5C9")
        d.rect(px - 3, ground - 81, 19, 6, GOLD)
        d.rect(px - 3, ground - 13, 19, 7, GOLD)
    d.polygon([(x - 13, ground - 93), (x + width / 2, ground - 138),
               (x + width + 13, ground - 93)], "#EEE2BE")
    d.polygon([(x + 13, ground - 100), (x + width / 2, ground - 127),
               (x + width - 13, ground - 100)], "#B6A477")
    flag(d, x + width * .39, ground - 81, "us", 1.2)


def lead(d, story, x, y, w):
    number = story["id"]
    owner = f"card-{number}"
    d.rect(x, y, w, 260, {1: GREEN, 2: NAVY, 3: RED}[number], extra=f'data-art="{number}"')
    bounds = [x + 16, y + 10, w - 32, 240]
    d.circle(x + 29, y + 28, 13, GOLD)
    d.text(x + 29, y + 33, str(number), 15, NAVY, bold=True, anchor="middle", bounds=bounds, owner=owner)
    d.text(x + 52, y + 35, story["place"].upper(), 20, WHITE, bold=True, bounds=bounds, owner=owner)
    if number == 1:
        d.text(x + 23, y + 113, "65 / 130", 67, GOLD, serif=True, bold=True, bounds=bounds,
               role="art-callout", owner=owner)
        d.text(x + 25, y + 144, "COALITION SEATS · 66 NEEDED", 18, WHITE, bold=True, bounds=bounds, owner=owner)
        d.text(x + 25, y + 177, "National 40  +  ACT 13", 20, WHITE, bounds=bounds, owner=owner)
        d.text(x + 25, y + 204, "+  NZ First 12", 20, WHITE, bounds=bounds, owner=owner)
        beehive(d, x + w - 139, y + 205, .9)
        # 130 seats, to scale. Coalition = 40 + 13 + 12 = 65, majority at 66.
        left, width = x + 25, w - 50
        d.raw('<g data-chart="nz-seats" data-total="130" data-coalition="65" data-majority="66">')
        offset = 0
        for seats, color in ((40, "#6CB4CC"), (13, GOLD), (12, WHITE), (65, "#396A58")):
            d.rect(left + offset / 130 * width, y + 223, seats / 130 * width, 16, color)
            offset += seats
        majority = left + width * 66 / 130
        d.line([(majority, y + 215), (majority, y + 246)], GOLD, 2)
        d.raw('</g>')
    elif number == 2:
        d.text(x + 24, y + 112, "+1.60%", 67, GOLD, serif=True, bold=True, bounds=bounds,
               role="art-callout", owner=owner)
        d.text(x + 26, y + 143, "S&P 500 · FRIDAY CLOSE", 18, WHITE, bold=True, bounds=bounds, owner=owner)
        # Two comparable closing changes; no invented intraday price path.
        d.raw('<g data-chart="closing-gains" data-sp500="1.60" data-nasdaq="2.31">')
        d.text(x + 26, y + 177, "S&P 500", 17, WHITE, bold=True, bounds=bounds, owner=owner)
        d.rect(x + 122, y + 163, 130 * 1.60 / 2.31, 16, GOLD)
        d.text(x + 26, y + 213, "NASDAQ", 17, WHITE, bold=True, bounds=bounds, owner=owner)
        d.rect(x + 122, y + 199, 130, 16, MINT)
        d.text(x + 264, y + 213, "+2.31%", 18, MINT, bold=True, bounds=bounds, owner=owner)
        d.raw('</g>')
        for offset, height in ((0, 117), (39, 147), (80, 126), (124, 166)):
            building(d, x + w - 235 + offset, y + 212, 31, height, "#203E53")
        exchange(d, x + w - 264, y + 242, 232)
    else:
        d.text(x + 24, y + 103, "UNVERIFIED", 47, GOLD, bold=True, bounds=bounds,
               role="art-callout", owner=owner)
        d.text(x + 26, y + 133, "IRGC ACCOUNT · NOT CONFIRMED", 18, WHITE, bold=True, bounds=bounds, owner=owner)
        d.rect(x, y + 151, w, 109, SEA)
        # Schematic land and sea, not a purported photograph of a verified blast.
        d.polygon([(x + 375, y + 151), (x + 416, y + 160), (x + 459, y + 151),
                   (x + 489, y + 167), (x + w, y + 168), (x + w, y + 151)], "#8B6F59")
        for row in range(4):
            yy = y + 181 + row * 19
            d.line([(x + 18, yy), (x + 95, yy - 5), (x + 175, yy),
                    (x + 253, yy - 3), (x + 330, yy)], "#49798A", 1.5)
        d.polygon([(x + 92, y + 198), (x + 537, y + 198), (x + 505, y + 224),
                   (x + 127, y + 224)], "#E7DFC7")
        d.rect(x + 139, y + 162, 70, 36, WHITE)
        d.rect(x + 149, y + 173, 37, 10, NAVY)
        d.rect(x + 155, y + 151, 11, 11, SAND)
        d.rect(x + 232, y + 178, 229, 20, SAND)
        for dx in range(247, 455, 22):
            d.line([(x + dx, y + 181), (x + dx, y + 195)], "#A39170", 1)
        d.line([(x + 111, y + 197), (x + 517, y + 197)], GOLD, 2)
        d.line([(x + 342, y + 165), (x + 342, y + 198)], GOLD, 2)
        d.text(x + w - 20, y + 246, "SYMBOLIC VESSEL · INCIDENT NOT VERIFIED", 13, WHITE,
               anchor="end", bounds=bounds, owner=owner)


def support(d, story, x, y, w, measure, fit):
    kind, number = story["art"], story["id"]
    owner = f"card-{number}"
    bg = RED if kind == "village" else GREEN if kind in ("aflw", "chemist") else NAVY
    d.rect(x, y, w, 125, bg, extra=f'data-art="{number}"')
    bounds = [x + 12, y + 8, w - 24, 109]
    d.circle(x + 24, y + 22, 11, GOLD)
    d.text(x + 24, y + 26, str(number), 12, NAVY, bold=True, anchor="middle", bounds=bounds, owner=owner)
    place = story["place"].upper()
    d.text(x + 43, y + 27, place, fit(place, 14, w - 60, 11, bold=True), WHITE,
           bold=True, bounds=bounds, owner=owner)
    ax, ground = x + w - 139, y + 120
    if kind == "shanghai":
        building(d, ax + 6, ground, 19, 48)
        building(d, ax + 78, ground, 23, 66)
        d.polygon([(ax + 102, ground), (ax + 107, y + 51), (ax + 120, y + 43),
                   (ax + 126, ground)], "#6D8B99")
        d.line([(ax + 49, y + 43), (ax + 49, ground)], "#F0C38B", 3)
        for yy, radius in ((67, 12), (92, 7)):
            d.circle(ax + 49, y + yy, radius, "#DE9B67")
            d.ellipse(ax + 49, y + yy - 2, radius, 3, GOLD)
        d.line([(ax + 39, y + 100), (ax + 32, ground), (ax + 66, ground), (ax + 58, y + 100)], SAND, 3)
    elif kind == "tokyo":
        building(d, ax + 1, ground, 23, 42)
        building(d, ax + 97, ground, 27, 52)
        d.polygon([(ax + 36, ground), (ax + 61, y + 42), (ax + 85, ground)], "#D87855")
        for yy, left, right in ((74, 51, 70), (94, 45, 77), (111, 39, 83)):
            d.line([(ax + left, y + yy), (ax + right, y + yy)], SAND, 2)
        d.line([(ax + 61, y + 36), (ax + 61, y + 53)], WHITE, 2)
        flag(d, ax + 89, y + 44, "jp", .7)
    elif kind == "mumbai":
        d.rect(ax + 17, y + 71, 95, 48, SAND)
        d.rect(ax + 11, y + 65, 107, 9, GOLD)
        for dx in (17, 96):
            d.rect(ax + dx, y + 53, 16, 66, "#D1B884")
            d.polygon([(ax + dx - 2, y + 53), (ax + dx + 8, y + 43),
                       (ax + dx + 18, y + 53)], GOLD)
        d.raw(f'<path d="M {ax+51} {ground} V {y+96} a 14 17 0 0 1 28 0 V {ground}" fill="{NAVY}"/>')
        flag(d, ax + 43, y + 40, "in", .65)
    elif kind == "kyiv":
        flag(d, ax + 76, y + 44, "ua", .9)
        d.rect(ax + 18, y + 55, 46, 52, "#2B566B", radius=3)
        d.polygon([(ax + 36, y + 104), (ax + 48, y + 117), (ax + 51, y + 104)], "#2B566B")
        for dx in (29, 46):
            d.circle(ax + dx, y + 72, 6, GOLD)
            d.line([(ax + dx + 4, y + 74), (ax + dx - 3, y + 87)], GOLD, 4)
        d.rect(ax + 89, y + 98, 24, 22, SAND)
        d.ellipse(ax + 101, y + 89, 12, 7, GOLD)
        d.line([(ax + 101, y + 78), (ax + 101, y + 87)], GOLD, 2)
    elif kind == "village":
        d.circle(ax + 110, y + 54, 11, GOLD)
        d.line([(ax + 1, ground), (ax + 128, ground)], "#996948", 2)
        for dx, yy in ((3, 89), (44, 103), (85, 90)):
            d.rect(ax + dx + 4, y + yy, 29, 29 if yy == 89 else 119 - yy, SAND)
            d.polygon([(ax + dx, y + yy), (ax + dx + 18, y + yy - 23),
                       (ax + dx + 37, y + yy)], "#C5935D")
            d.rect(ax + dx + 15, y + yy + 9, 8, max(5, 119 - yy - 9), RED)
    elif kind == "fishers":
        d.line([(ax - 4, y + 113), (ax + 131, y + 113)], "#73B8C4", 2)
        d.polygon([(ax - 3, y + 93), (ax + 126, y + 93), (ax + 106, y + 110),
                   (ax + 14, y + 110)], SAND)
        d.rect(ax + 9, y + 64, 28, 29, GOLD)
        for i in range(6):
            d.circle(ax + 46 + i * 11, y + 81, 3.5, WHITE)
            d.rect(ax + 43 + i * 11, y + 85, 6, 8, "#9CBBC4")
        d.line([(ax + 117, y + 43), (ax + 117, y + 93)], WHITE, 2)
    elif kind == "aflw":
        d.ellipse(ax + 64, y + 93, 66, 29, "#185037", "#70A884", 2)
        d.line([(ax + 64, y + 66), (ax + 64, y + 121)], "#70A884", 1)
        for dx, top in ((7, 48), (20, 39), (33, 39), (46, 48)):
            d.line([(ax + dx, y + top), (ax + dx, y + 79)], WHITE, 2)
        for px, yy, color in ((ax + 62, y + 69, WHITE), (ax + 100, y + 77, "#82B9D3")):
            d.circle(px, yy, 5, SAND)
            d.line([(px, yy + 9), (px - 3, yy + 25)], color, 8)
            d.line([(px - 3, yy + 24), (px - 12, yy + 41)], color, 4)
            d.line([(px - 3, yy + 24), (px + 9, yy + 38)], color, 4)
        d.ellipse(ax + 83, y + 70, 7, 4, GOLD)
    elif kind == "racing":
        d.raw(f'<path d="M {ax-1} {y+112} C {ax+33} {y+46}, {ax+103} {y+45}, {ax+131} {y+105}" fill="none" stroke="#355566" stroke-width="22"/>')
        d.raw(f'<path d="M {ax-1} {y+112} C {ax+33} {y+46}, {ax+103} {y+45}, {ax+131} {y+105}" fill="none" stroke="#77959B" stroke-width="1"/>')
        for dx in (35, 87):
            d.rect(ax + dx, y + 75, 13, 32, "#08131C", radius=2)
        d.polygon([(ax + 16, y + 95), (ax + 54, y + 85), (ax + 76, y + 85),
                   (ax + 122, y + 95), (ax + 79, y + 106), (ax + 51, y + 106)], WHITE)
        d.rect(ax + 58, y + 74, 15, 39, GOLD, radius=3)
        d.circle(ax + 66, y + 94, 5, NAVY)
    elif kind == "chemist":
        d.rect(ax + 75, y + 82, 43, 36, "#8EB5A2")
        d.line([(ax + 83, y + 90), (ax + 109, y + 90)], GREEN, 3)
        d.polygon([(ax + 89, y + 74), (ax + 112, y + 60), (ax + 123, y + 76),
                   (ax + 99, y + 91)], WHITE)
        d.polygon([(ax + 26, y + 48), (ax + 47, y + 48), (ax + 45, y + 73),
                   (ax + 65, y + 108), (ax + 60, y + 118), (ax + 12, y + 118),
                   (ax + 8, y + 108), (ax + 29, y + 73)], WHITE)
        d.polygon([(ax + 16, y + 101), (ax + 31, y + 96), (ax + 52, y + 104),
                   (ax + 58, y + 111), (ax + 54, y + 114), (ax + 19, y + 114)], "#4F9D79")
    elif kind == "shopping":
        d.rect(ax + 7, y + 43, 55, 78, SAND, radius=5)
        d.rect(ax + 13, y + 51, 43, 58, "#2D5E72", radius=2)
        d.rect(ax + 24, y + 66, 20, 20, GOLD, radius=2)
        for offset in (0, 7, 14):
            d.line([(ax + 27 + offset, y + 62), (ax + 27 + offset, y + 66)], GOLD, 2)
            d.line([(ax + 27 + offset, y + 86), (ax + 27 + offset, y + 90)], GOLD, 2)
        d.line([(ax + 71, y + 80), (ax + 81, y + 105), (ax + 118, y + 105), (ax + 126, y + 84)], GOLD, 3)
        d.line([(ax + 78, y + 84), (ax + 126, y + 84)], GOLD, 3)
        d.circle(ax + 87, y + 114, 4, WHITE)
        d.circle(ax + 114, y + 114, 4, WHITE)
        d.circle(ax + 104, y + 60, 10, "none", WHITE, 2)
        d.line([(ax + 112, y + 67), (ax + 120, y + 75)], WHITE, 3)

    size = fit(story["callout"], 38, w - 154, 32, bold=True)
    d.text(x + 15, y + 75, story["callout"], size, GOLD, bold=True,
           bounds=[x + 12, y + 40, w - 148, 43], role="art-callout", owner=owner)
    caption = story["art_label"]
    caption_size = fit(caption, 12, w - 152, 10.5, bold=True)
    d.lines(x + 15, y + 100, caption, caption_size, w - 152, 2, 13, color=WHITE,
            bold=True, bounds=[x + 12, y + 86, w - 148, 32], owner=owner)
