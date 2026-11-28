"""Original SVG newsroom cover, rendered by Chromium at 2048² and reduced with Lanczos.

This is an optional, local build tool. The competition's offline Node entrypoint
only validates and copies the committed PNG. No third-party artwork is imported.
"""

from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import hashlib
from html import escape
import json
import math
import os
from pathlib import Path
import shutil
import time
import zipfile

from PIL import Image, ImageFont
from playwright.sync_api import sync_playwright

from illustrations import lead as explanatory_lead, support as explanatory_support
from cartography import detail_map


ROOT = Path(__file__).resolve().parent
PAPER, INK, RULE = "#F7F3EB", "#161616", "#C8C0B0"
NAVY, EMERALD, CRIMSON, CHARCOAL = "#0B1F33", "#0B3B2E", "#4A1216", "#1C252E"
GOLD, WHITE, LAND, SECOND = "#F2CC78", "#FFFCF5", "#4B8B6B", "#39444B"
STATUS = {"OFFICIAL": "#225D42", "OFFICIALS": "#28566A", "REPORTED": "#62513F",
          "FORECAST": "#355C85", "CLAIM": "#963A2F"}
ZONES = {"masthead": [0, 340], "leads": [350, 930], "support": [940, 1490],
         "lower": [1500, 1940], "footer": [1950, 2048]}
DESIGN = "edited-geographic"


@lru_cache(maxsize=256)
def typeface(size: float, serif: bool = False, bold: bool = False):
    names = { (True, True): "georgiab.ttf", (True, False): "georgia.ttf",
              (False, True): "arialbd.ttf", (False, False): "arial.ttf" }
    path = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / names[serif, bold]
    if not path.is_file():
        raise FileNotFoundError(f"Install Georgia and Arial for an exact rebuild: {path}")
    return ImageFont.truetype(str(path), round(size * 4))


def measure(value, size, serif=False, bold=False):
    return typeface(size, serif, bold).getlength(value) / 4


def wrap(value, size, width, max_lines, serif=False, bold=False):
    result = []
    for paragraph in value.split("\n"):
        current = ""
        for word in paragraph.split():
            if measure(word, size, serif, bold) > width:
                raise ValueError(f"Word cannot fit without truncation: {word}")
            proposal = f"{current} {word}" if current else word
            if measure(proposal, size, serif, bold) > width:
                result.append(current)
                current = word
            else:
                current = proposal
        result.append(current)
    if len(result) > max_lines:
        raise ValueError(f"{len(result)} lines exceed {max_lines}: {value!r}")
    return result


def fit(value, size, width, minimum, serif=False, bold=False):
    while size >= minimum:
        if measure(value, size, serif, bold) <= width:
            return size
        size -= .5
    raise ValueError(f"Text does not fit at its minimum {minimum}px: {value!r}")


def load_ledger(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data["stories"]
    if data["date"] != "2026-11-27" or len(items) != 38:
        raise ValueError("The Friday edition needs exactly 38 stories.")
    if [s["id"] for s in items] != list(range(1, 39)):
        raise ValueError("IDs must be consecutive, 1–38.")
    if set(s["region"] for s in items) != set(data["regions"]) or len(data["regions"]) != 7:
        raise ValueError("All seven regional groups must be covered.")
    for story in items:
        for field in ("place", "headline", "source", "evidence", "url", "reported"):
            if not isinstance(story.get(field), str) or not story[field].strip():
                raise ValueError(f"Missing {field} for story {story['id']}")
        if story["reported"] != data["date"] or not story["url"].startswith("https://"):
            raise ValueError(f"Story {story['id']} has no dated, public source.")
        if story["tag"] not in STATUS:
            raise ValueError(f"Unrecognised evidence type in story {story['id']}")
        if not -90 <= story["lat"] <= 90 or not -180 <= story["lon"] <= 180:
            raise ValueError(f"Invalid map coordinate in story {story['id']}")
    if items[2]["tag"] != "CLAIM":
        raise ValueError("The Hormuz report must remain explicitly unverified.")
    return data


class Drawing:
    def __init__(self):
        self.parts = []
        self.serial = 0

    def raw(self, value):
        self.parts.append(value)

    def rect(self, x, y, w, h, fill, stroke=None, radius=0, extra=""):
        self.raw(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                 f'rx="{radius}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="1"' if stroke else "") + f' {extra}/>')

    def line(self, coords, color, width=1, extra=""):
        points = " ".join(f"{x:.2f},{y:.2f}" for x, y in coords)
        self.raw(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="{width}" '
                 f'stroke-linecap="round" stroke-linejoin="round" {extra}/>')

    def polygon(self, coords, color, extra=""):
        points = " ".join(f"{x:.2f},{y:.2f}" for x, y in coords)
        self.raw(f'<polygon points="{points}" fill="{color}" {extra}/>')

    def circle(self, x, y, r, fill, stroke=None, width=1):
        self.raw(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}"' +
                 (f' stroke="{stroke}" stroke-width="{width}"' if stroke else "") + '/>')

    def ellipse(self, x, y, rx, ry, fill, stroke=None, width=1):
        self.raw(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{fill}"' +
                 (f' stroke="{stroke}" stroke-width="{width}"' if stroke else "") + '/>')

    def text(self, x, baseline, value, size=20, color=INK, serif=False, bold=False,
             anchor="start", bounds=None, role="label", owner="page"):
        if bounds is None:
            bounds = [28, 18, 1992, 2012]
        self.serial += 1
        b = ",".join(f"{v:.2f}" for v in bounds)
        family = "Georgia" if serif else "Arial"
        self.raw(f'<text id="t{self.serial:04d}" class="audit-text" x="{x:.2f}" y="{baseline:.2f}" '
                 f'font-family="{family}" font-size="{size}" font-weight="{700 if bold else 400}" '
                 f'text-anchor="{anchor}" fill="{color}" data-bounds="{b}" data-role="{role}" '
                 f'data-owner="{owner}">{escape(str(value))}</text>')

    def lines(self, x, baseline, value, size, width, max_lines, leading, **kwargs):
        rows = wrap(value, size, width, max_lines, kwargs.get("serif", False), kwargs.get("bold", False))
        for i, row in enumerate(rows):
            self.text(x, baseline + i * leading, row, size, **kwargs)
        return len(rows)

    def pill(self, x, y, label, color, size=13, height=25, pad=10, radius=2, owner="page"):
        width = math.ceil(measure(label, size, bold=True)) + pad * 2
        self.rect(x, y, width, height, color, radius=radius)
        self.text(x + pad, y + height / 2 + size * .34, label, size, WHITE, bold=True,
                  bounds=[x + 3, y + 1, width - 6, height - 2], role="badge", owner=owner)
        return width


def masthead(d, data):
    hardened = DESIGN == "hardened"
    edited = DESIGN in ("edited", "edited-geographic", "refined-geographic")
    d.line([(40, 18), (2008, 18)], INK, 2)
    d.text(40, 39, "THE DAY, DRAWN", 20, bold=True)
    d.text(2008, 39, "38 STORIES  /  7 REGIONS  /  ONE FRIDAY", 18, SECOND, anchor="end")
    title_size = fit(data["edition"], 100, 1968, 85, serif=True, bold=True)
    d.text(37, 139, data["edition"], title_size, serif=True, bold=True,
           bounds=[32, 45, 1980, 119], role="date")
    dek = ("NZ falls one seat short. US stocks rally. Iran’s tanker-mine account remains unverified." if edited else
           "New Zealand’s final count. Wall Street’s rebound. A tanker claim that remains unverified.")
    d.text(42, 184 if hardened else 188, dek,
           24 if hardened else 26, SECOND, serif=True, bounds=[40, 161, 1968, 33])
    counts = Counter(s["region"] for s in data["stories"])
    x = 40
    for name, color in data["regions"].items():
        label = f"{name.upper()}  {counts[name]}"
        x += d.pill(x, 195 if hardened else 201, label, color, 14, 25 if hardened else 28, 13, 14) + 12
    d.text(2008, 214 if hardened else 221, "EAST ASIA INCLUDES SOUTHEAST ASIA", 13, SECOND, anchor="end",
           bounds=[x, 196 if hardened else 202, 2010 - x, 28])

    d.rect(40, 228 if hardened else 238, 1968, 76 if hardened else 66, NAVY)
    d.text(54, 239 if hardened else 248, "THE DAY IN NUMBERS", 10.5, GOLD, bold=True,
           bounds=[52, 227 if hardened else 237, 1944, 15])
    metrics = [("65 / 130", "NZ COALITION SEATS · 66 NEEDED"), ("+1.60%", "S&P 500 · FRIDAY CLOSE"),
               ("+4.2%", "CHINA · CSI 300 INDEX"), ("14", "SUDAN DEATHS · RIGHTS GROUP"),
               ("2.9%", "TOKYO CORE CPI · YEAR ON YEAR"), ("44–18", "NORTH MELBOURNE · AFLW FINAL")]
    for i, (value, label) in enumerate(metrics):
        left = 40 + i * 328
        if i:
            d.line([(left, 245 if hardened else 258), (left, 296)], "#506276")
        d.text(left + 14, 277 if hardened else 280, value, 37 if hardened else 30,
               GOLD if i in (0, 2, 3) else WHITE, serif=True, bold=True,
               bounds=[left + 12, 241 if hardened else 251, 304, 46 if hardened else 37], role="metric")
        d.text(left + 14, 300 if hardened else 299, label, 14 if hardened else 11.5, WHITE, bold=True,
               bounds=[left + 12, 286 if hardened else 288, 304, 18 if hardened else 16], role="metric-caption")

    d.rect(40, 312, 1968, 28, CHARCOAL)
    refined = DESIGN == "refined-geographic"
    d.text(54, 331, "THE DAY IN UTC", 15 if refined else 14, GOLD, bold=True, bounds=[52, 314, 240, 24])
    rail = [("01:00", "NZ FINAL COUNT"), ("02:21", "SEOUL REPORT"),
            ("13:30", "HORMUZ REPORT"), ("18:00", "NYSE EARLY CLOSE")]
    for i, (clock, event) in enumerate(rail):
        left = 330 + i * 411
        d.text(left, 332, clock, 20 if refined else 18, GOLD, bold=True,
               bounds=[left, 314, 75, 24], role="utc-clock")
        d.text(left + 80, 331, event, 16.5 if refined else 14.5, WHITE, bold=True,
               bounds=[left + 80, 314, 310, 24], role="utc-event")


def lead_scene(d, story, x, y, w):
    if DESIGN in ("explanatory", "fusion"):
        return explanatory_lead(d, story, x, y, w)
    colors = [EMERALD, "#0E1E32", CRIMSON]
    d.rect(x, y, w, 260, colors[story["id"] - 1], extra=f'data-art="{story["id"]}"')
    owner = f"card-{story['id']}"
    inside = [x + 16, y + 12, w - 32, 236]
    d.circle(x + 29, y + 29, 13, GOLD)
    d.text(x + 29, y + 34, str(story["id"]), 15, INK, bold=True, anchor="middle", bounds=inside, owner=owner)
    d.text(x + 52, y + 35, story["place"].upper(), 19, WHITE, bold=True, bounds=inside, owner=owner)
    size = 67 if story["id"] != 3 else 47
    d.text(x + 24, y + 111, story["callout"], size, GOLD, serif=story["id"] != 3, bold=True,
           bounds=inside, role="art-callout", owner=owner)
    d.text(x + 26, y + 140, story["art_label"], 15, WHITE, bold=True, bounds=inside, owner=owner)
    if story["id"] == 1:
        cx = x + w * .76
        d.rect(x + 22, y + 229, w - 44, 8, "#3D7960")
        for row, (rx, yy) in enumerate([(55, 111), (71, 135), (87, 160), (101, 186)]):
            d.rect(cx - rx, y + yy, rx * 2, 24, "#D8C390")
            d.ellipse(cx, y + yy, rx, 11, "#F5DFAB")
            d.line([(cx - rx + 8, y + yy + 14), (cx + rx - 8, y + yy + 14)], "#826F49", 2)
        d.rect(cx - 20, y + 88, 40, 12, "#F5DFAB")
        d.polygon([(x + 252, y + 231), (x + 277, y + 179), (x + 345, y + 179), (x + 369, y + 231)], "#BCA775")
        d.rect(cx - 13, y + 204, 26, 32, "#214C3D")
        d.text(x + 25, y + 194, "National 40  +  ACT 13", 19, WHITE, bounds=[x + 24, y + 168, 280, 65], owner=owner)
        d.text(x + 25, y + 222, "+  NZ First 12", 19, WHITE, bounds=[x + 24, y + 168, 280, 65], owner=owner)
    elif story["id"] == 2:
        for bx, bh in [(20, 40), (65, 65), (112, 53), (157, 82), (207, 60), (257, 92)]:
            d.rect(x + bx, y + 242 - bh, 33, bh, "#294457")
            for dy in range(12, bh - 3, 16):
                d.rect(x + bx + 8, y + 242 - bh + dy, 5, 5, GOLD)
                d.rect(x + bx + 21, y + 242 - bh + dy, 5, 5, "#A5C7B5")
        fx = x + w - 263
        d.polygon([(fx, y + 175), (fx + 117, y + 139), (fx + 238, y + 175)], "#EEE1BC")
        d.rect(fx + 9, y + 176, 220, 14, "#D5C398")
        for i in range(6):
            d.rect(fx + 24 + i * 34, y + 191, 15, 42, "#E7D9AF")
        d.rect(fx, y + 233, 240, 12, "#EEE1BC")
        d.line([(x + 351, y + 131), (x + 405, y + 120), (x + 454, y + 90), (x + 520, y + 67),
                (x + 600, y + 49)], "#83CFAC", 7)
        d.polygon([(x + 583, y + 40), (x + 613, y + 44), (x + 594, y + 68)], "#83CFAC")
    else:
        d.rect(x, y + 176, w, 84, "#123A4A")
        for yy in (190, 218, 245):
            d.line([(x + 20, y + yy), (x + 107, y + yy - 5), (x + 181, y + yy),
                    (x + 255, y + yy - 4), (x + 329, y + yy)], "#477D83", 2)
        d.polygon([(x + 111, y + 186), (x + 527, y + 186), (x + 493, y + 217), (x + 146, y + 217)], "#E8DCC0")
        d.rect(x + 155, y + 154, 75, 32, "#F3E5C5")
        d.rect(x + 165, y + 164, 38, 10, "#123A4A")
        d.rect(x + 253, y + 166, 220, 20, "#BDAC85")
        d.line([(x + 342, y + 148), (x + 342, y + 186)], GOLD, 3)
        d.polygon([(x + 534, y + 162), (x + 568, y + 143), (x + 603, y + 162), (x + 573, y + 172)], "#805449")
        d.text(x + w - 20, y + 244, "SYMBOLIC ILLUSTRATION", 12, WHITE, anchor="end", bounds=inside, owner=owner)


def lead_card(d, story, x, w, color):
    y, height = 350, 580
    owner = f"card-{story['id']}"
    d.rect(x, y, w, height, PAPER, RULE,
           extra=f'data-card="{story["id"]}" data-kind="lead" data-zone="leads" data-padding="24"')
    lead_scene(d, story, x, y, w)
    b = [x + 20, 622, w - 40, 292]
    d.text(x + 24, 646, story["region"].upper() + " / " +
           {1: "ELECTION", 2: "MARKETS", 3: "MARITIME REPORT"}[story["id"]],
           18, color, bold=True, bounds=b, owner=owner)
    titles = {1: "One seat short of\na majority", 2: "Wall Street ends\nthe week higher",
              3: "Iran says a tanker\nstruck a mine"}
    if DESIGN in ("edited", "edited-geographic", "refined-geographic"):
        titles = {1: "NZ coalition finishes\none seat short", 2: "US stocks rally in\nshortened session",
                  3: "Iran says tanker hit\na mine in Hormuz"}
    d.lines(x + 24, 696, titles[story["id"]], 42 if DESIGN == "hardened" else 40, w - 48, 2, 49,
            serif=True, bold=True, bounds=b, role="headline", owner=owner)
    summary = story["summary"] if story["id"] != 3 else "IRGC reports a blast near Ghanem Island.\nShip and incident remain unconfirmed."
    legible = DESIGN in ("hardened", "refined-geographic")
    d.lines(x + 24, 790, summary, 26 if legible else 23, w - 48, 2, 32 if legible else 30,
            color=INK if legible else SECOND,
            bounds=b, role="summary", owner=owner)
    d.line([(x + 24, 847), (x + w - 24, 847)], RULE)
    d.text(x + 24, 872, story["source"], 17, SECOND, bold=True, bounds=b, role="source", owner=owner)
    tag = "UNVERIFIED CLAIM" if story["id"] == 3 else story["tag"]
    d.pill(x + 24, 886, tag, STATUS[story["tag"]], 15.5 if DESIGN == "refined-geographic" else 14,
           27, 12, owner=owner)
    d.text(x + w - 24, 907, "27 NOV", 15, SECOND, anchor="end", bounds=b, owner=owner)


def support_scene(d, story, x, y, w):
    if DESIGN in ("explanatory", "fusion"):
        return explanatory_support(d, story, x, y, w, measure, fit)
    kind = story["art"]
    bg = {"village": CRIMSON, "tokyo": "#0E1E32", "mumbai": CHARCOAL,
          "chemist": EMERALD, "aflw": EMERALD, "shopping": "#0E1E32"}.get(kind, "#0E1E32")
    owner = f"card-{story['id']}"
    d.rect(x, y, w, 125, bg, extra=f'data-art="{story["id"]}"')
    d.circle(x + 24, y + 22, 11, GOLD)
    b = [x + 12, y + 9, w - 24, 107]
    d.text(x + 24, y + 26, str(story["id"]), 12, INK, bold=True, anchor="middle", bounds=b, owner=owner)
    place = story["place"].upper()
    label_size = fit(place, 14, w - 60, 11, bold=True)
    d.text(x + 43, y + 27, place, label_size, WHITE, bold=True, bounds=b, owner=owner)
    art_x, art_y = x + w - 138, y + 43
    if kind in ("shanghai", "tokyo", "mumbai", "kyiv"):
        for i, hh in enumerate([31, 45, 35, 63, 43, 55]):
            d.rect(art_x + i * 19, y + 123 - hh, 15, hh, "#385363")
            d.rect(art_x + i * 19 + 5, y + 128 - hh, 4, 5, GOLD)
        if kind == "shanghai":
            d.line([(art_x + 50, y + 83), (art_x + 50, y + 119)], "#D28965", 3)
            d.ellipse(art_x + 50, y + 79, 11, 5, "#ECBD89")
            d.line([(art_x + 50, y + 49), (art_x + 50, y + 73)], "#ECBD89", 3)
        elif kind == "tokyo":
            d.polygon([(art_x + 61, y + 116), (art_x + 82, y + 51), (art_x + 103, y + 116)], "#D86C50")
            for yy in (87, 102):
                d.line([(art_x + 69, y + yy), (art_x + 95, y + yy)], GOLD, 2)
        elif kind == "kyiv":
            d.ellipse(art_x + 62, y + 64, 14, 17, GOLD)
            d.polygon([(art_x + 48, y + 66), (art_x + 62, y + 42), (art_x + 76, y + 66)], GOLD)
            d.rect(art_x + 48, y + 76, 28, 43, "#D8C28C")
    elif kind == "village":
        d.circle(art_x + 102, y + 52, 12, GOLD)
        for bx, yy in [(0, 92), (43, 102), (83, 83)]:
            d.polygon([(art_x + bx, y + yy), (art_x + bx + 19, y + yy - 19),
                       (art_x + bx + 38, y + yy)], "#C29460")
            d.rect(art_x + bx + 3, y + yy, 32, 22, "#E2BF83")
            d.rect(art_x + bx + 15, y + yy + 9, 8, 13, "#6D392B")
    elif kind == "fishers":
        d.line([(art_x - 10, y + 112), (art_x + 125, y + 112)], "#7DC3BE", 2)
        d.polygon([(art_x - 7, y + 91), (art_x + 116, y + 91), (art_x + 96, y + 110),
                   (art_x + 10, y + 110)], "#E7D7B2")
        d.rect(art_x + 8, y + 67, 34, 24, GOLD)
        d.line([(art_x + 82, y + 45), (art_x + 82, y + 91)], "#E7D7B2", 2)
        for i in range(6):
            d.circle(art_x + 50 + i * 10, y + 81, 3, WHITE)
    elif kind == "aflw":
        d.ellipse(art_x + 61, y + 87, 65, 33, "none", "#649A79", 2)
        for px, color in [(art_x + 32, WHITE), (art_x + 90, "#83ADCB")]:
            d.circle(px, y + 65, 6, "#E0B381")
            d.line([(px, y + 74), (px, y + 94)], color, 8)
            d.line([(px, y + 93), (px - 10, y + 113)], color, 4)
            d.line([(px, y + 93), (px + 9, y + 113)], color, 4)
        d.ellipse(art_x + 63, y + 83, 8, 4, GOLD)
    elif kind == "racing":
        d.ellipse(art_x + 61, y + 86, 65, 27, "none", "#66858B", 3)
        d.polygon([(art_x + 6, y + 88), (art_x + 37, y + 75), (art_x + 82, y + 75),
                   (art_x + 119, y + 88), (art_x + 81, y + 98), (art_x + 39, y + 98)], "#D6E5DD")
        for bx in (24, 89):
            d.rect(art_x + bx, y + 68, 13, 34, "#10191F", radius=3)
        d.rect(art_x + 53, y + 68, 18, 33, GOLD, radius=4)
    elif kind == "chemist":
        d.polygon([(art_x + 48, y + 49), (art_x + 71, y + 49), (art_x + 69, y + 70),
                   (art_x + 91, y + 108), (art_x + 85, y + 118), (art_x + 33, y + 118),
                   (art_x + 27, y + 108), (art_x + 50, y + 70)], WHITE)
        d.polygon([(art_x + 36, y + 99), (art_x + 53, y + 95), (art_x + 74, y + 102),
                   (art_x + 84, y + 110), (art_x + 79, y + 114), (art_x + 39, y + 114)], "#6CB797")
    elif kind == "shopping":
        d.rect(art_x + 11, y + 48, 49, 72, "#E6D6AF", radius=5)
        d.rect(art_x + 16, y + 55, 39, 55, "#28556A", radius=2)
        d.rect(art_x + 78, y + 82, 42, 36, GOLD)
        d.raw(f'<path d="M {art_x+86} {y+84} q 12 -30 25 0" fill="none" stroke="{GOLD}" stroke-width="4"/>')
    callout_size = fit(story["callout"], 38, w - 154, 32, bold=True)
    d.text(x + 15, y + 75, story["callout"], callout_size, GOLD, bold=True,
           bounds=[x + 12, y + 40, w - 148, 43], role="art-callout", owner=owner)
    caption = story["art_label"]
    cap_size = fit(caption, 11.5, w - 152, 10.5, bold=True)
    d.lines(x + 15, y + 100, caption, cap_size, w - 152, 2, 13,
            color=WHITE, bold=True, bounds=[x + 12, y + 86, w - 148, 32], owner=owner)


def support_card(d, story, x, y, w):
    owner = f"card-{story['id']}"
    d.rect(x, y, w, 270, PAPER, RULE,
           extra=f'data-card="{story["id"]}" data-kind="support" data-zone="support" data-padding="14"')
    support_scene(d, story, x, y, w)
    b = [x + 12, y + 137, w - 24, 121]
    d.lines(x + 14, y + (161 if DESIGN == "hardened" else 159), story["headline"],
            25 if DESIGN == "hardened" else 23, w - 32, 2, 28,
            serif=True, bold=True, bounds=b, role="headline", owner=owner)
    d.lines(x + 14, y + 214, story["summary"], 18 if DESIGN == "hardened" else 17, w - 28, 2, 21,
            color=INK if DESIGN == "hardened" else SECOND, bounds=b, role="summary", owner=owner)
    badge_size = 12.5 if DESIGN == "refined-geographic" else 11.5
    tag_width = math.ceil(measure(story["tag"], badge_size, bold=True)) + 16
    source_width = w - 44 - tag_width
    source_size = fit(story["source"], 12.5, source_width, 11, bold=True)
    d.text(x + 14, y + 254, story["source"], source_size, SECOND, bold=True,
           bounds=b, role="source", owner=owner)
    d.pill(x + w - 14 - tag_width, y + 238, story["tag"], STATUS[story["tag"]], badge_size, 20, 8, owner=owner)


def map_panel(d, data):
    insets = DESIGN in ("geographic", "edited-geographic", "refined-geographic")
    x, y, w, h = 40, 1500, 748, 440
    d.rect(x, y, w, h, NAVY, extra='data-zone="lower" data-map="world"')
    d.text(58, 1532, "WHERE THE NEWS HAPPENED", 23, GOLD, bold=True,
           bounds=[56, 1511, 716, 31])
    left, top, mw, mh = 64, 1557, 700, 184 if insets else 302
    d.rect(left, top, mw, mh, "none", extra='data-map-frame="world"')

    def project(lon, lat):
        return left + (lon + 180) / 360 * mw, top + (85 - lat) / 145 * mh

    for lon in (-120, -60, 0, 60, 120):
        px, _ = project(lon, 0)
        d.line([(px, top + 9), (px, top + mh)], "#29485B")
    for lat in (-30, 0, 30, 60):
        _, py = project(0, lat)
        d.line([(left, py), (left + mw, py)], "#29485B")
    continents = [
        [(-168,66),(-143,69),(-128,59),(-116,55),(-125,48),(-124,39),(-117,31),(-112,29),(-106,23),(-99,18),(-91,17),(-86,10),(-80,8),(-77,15),(-88,22),(-81,26),(-80,32),(-75,36),(-67,45),(-59,48),(-65,57),(-80,64),(-94,71),(-113,71),(-134,68)],
        [(-73,60),(-48,60),(-23,70),(-29,81),(-52,83),(-65,75)],
        [(-80,10),(-71,12),(-61,7),(-50,-1),(-35,-6),(-39,-18),(-48,-29),(-54,-35),(-64,-55),(-72,-49),(-73,-32),(-81,-6)],
        [(-10,36),(-9,44),(-2,49),(5,53),(10,55),(9,60),(20,70),(30,70),(28,60),(35,54),(39,48),(29,41),(24,37),(18,40),(15,37),(12,44),(4,43)],
        [(-17,35),(-6,36),(10,37),(24,32),(33,31),(34,22),(43,12),(51,11),(44,1),(40,-13),(33,-28),(20,-35),(12,-27),(10,-10),(1,4),(-12,7),(-17,20)],
        [(29,70),(53,72),(80,73),(108,74),(140,71),(177,65),(164,59),(151,59),(142,49),(134,43),(128,38),(122,32),(121,23),(112,20),(109,10),(103,1),(100,7),(97,18),(88,22),(82,8),(76,8),(71,22),(66,25),(58,24),(52,16),(43,13),(37,30),(29,40),(39,49),(29,59)],
        [(112,-22),(115,-14),(130,-12),(136,-15),(142,-11),(146,-20),(153,-27),(150,-36),(137,-38),(129,-33),(116,-34)],
        [(46,-13),(50,-16),(49,-24),(44,-26),(43,-21)],
        [(129,31),(132,34),(136,36),(141,43),(145,44),(141,39),(137,34)],
        [(-8,50),(-4,58),(0,59),(1,53)],
        [(166,-34),(173,-39),(177,-38),(174,-41),(169,-43),(166,-46),(173,-44),(178,-40)],
        [(96,5),(106,-6),(115,-8),(118,-5),(107,-3)],
        [(119,18),(123,13),(126,8),(124,5),(120,10)]
    ]
    for coast in continents:
        d.polygon([project(lon, lat) for lon, lat in coast], LAND)
    if insets:
        return detail_map(d, data, continents)
    # Positions stay geographic. Only the numbered label is displaced, with a leader.
    occupied, plotted = [], []
    for story in data["stories"]:
        ax, ay = project(story["lon"], story["lat"])
        radius = 16 if story["id"] <= 13 else 12
        options = []
        for distance in range(0, 145, 6):
            steps = 1 if distance == 0 else max(12, round(distance / 2))
            for n in range(steps):
                angle = math.tau * n / steps
                px, py = ax + math.cos(angle) * distance, ay + math.sin(angle) * distance
                if not (left + radius <= px <= left + mw - radius and top + radius <= py <= top + mh - radius):
                    continue
                if all(math.hypot(px - qx, py - qy) >= radius + qr + 4 for qx, qy, qr in occupied):
                    options.append((distance, py, px))
            if options:
                break
        if not options:
            raise ValueError(f"No non-colliding map label for {story['id']}")
        _, py, px = min(options)
        occupied.append((px, py, radius))
        plotted.append((story, ax, ay, px, py, radius))
    for story, ax, ay, px, py, radius in plotted:
        d.line([(ax, ay), (px, py)], "#91AF9D", 1)
        d.circle(ax, ay, 2.1, GOLD)
    for story, ax, ay, px, py, radius in plotted:
        color = data["regions"][story["region"]]
        d.raw(f'<g data-marker="{story["id"]}" data-radius="{radius}" data-lat="{story["lat"]}" data-lon="{story["lon"]}">')
        major = story["id"] <= 13
        emphasized = DESIGN == "hardened" and major
        d.circle(px, py, radius, GOLD if emphasized else color, WHITE, 2 if major else 1)
        d.text(px, py + 5, str(story["id"]), 17 if emphasized else 15 if major else 13,
               INK if emphasized else WHITE,
               bold=True, anchor="middle", bounds=[px - radius, py - radius, radius * 2, radius * 2],
               role="map-number", owner=f"map-{story['id']}")
        d.raw('</g>')
    d.text(58, 1894, "1–13  GOLD: ILLUSTRATED      14–38  COLOUR: BRIEFS" if DESIGN == "hardened" else
           "1–13  ILLUSTRATED STORIES      14–38  BRIEFS", 15, WHITE, bold=True,
           bounds=[56, 1877, 716, 23])
    d.text(58, 1920, "Lines connect spaced labels to locations. Map is schematic.", 14, "#B9CDC4",
           bounds=[56, 1904, 716, 24])


def briefs(d, data):
    d.text(808, 1532, "25 MORE STORIES FROM FRIDAY", 24, bold=True, bounds=[808, 1509, 1200, 29])
    short = {
        14: "Taiwan growth forecast: 13.28%", 15: "Germany passes €556bn budget",
        16: "OPEC+: Q1 targets may hold", 17: "FAO–WFP: 16 hunger hotspots",
        18: "UN: Costa Rica, admit Albanese", 19: "Sources: USAF cloud breached",
        20: "Spain campaign ends; vote Sun.", 21: "Taiwan campaign ends; vote Sat.",
        22: "Poland: $300m Palantir deal", 23: "Lan Tianli: suspended death term",
        24: "Mecca pact allies hold talks", 25: "US urged Iraq/Venezuela OPEC exit",
        26: "Duterte rules out resignation", 27: "Police: 17 killed in Plateau",
        28: "UN: cuts close women’s shelters", 29: "Dutch report: 26 turtles seized",
        30: "Sources: Modi to revive quota bill", 31: "Thailand probes river pollution",
        32: "Ministry: 13 Niger troops killed", 33: "S. Africa: NHI process cases fail",
        34: "Tripura: 16 civic bodies vote", 35: "Zimbabwe: $1.3bn cargo hub plan",
        36: "Cairo crash suspect arrested", 37: "Phakathi elected Durban mayor",
        38: "Cape Town names new committee"
    }
    large = DESIGN in ("large-briefs", "fusion")
    if not large:
        short = {
            14: "Taiwan lifts growth forecast to 13.28%", 15: "Germany passes €556bn 2027 budget",
            16: "OPEC+ seen holding Q1 oil targets", 17: "FAO–WFP flag 16 hunger hotspots",
            18: "UN urges Costa Rica to admit Albanese", 19: "Sources: Air Force Cloud One breached",
            20: "Spain’s campaign ends; vote Sunday", 21: "Taiwan campaigns close; vote Saturday",
            22: "Poland signs $300m Palantir AI deal", 23: "Lan Tianli gets suspended death sentence",
            24: "Mecca pact allies hold defence talks", 25: "US urged Iraq, Venezuela to leave OPEC",
            26: "Sara Duterte rules out resignation", 27: "Police report 17 killed in Plateau",
            28: "UN: cuts close women’s refugee shelters", 29: "Dutch report seizure of 26 rare turtles",
            30: "Sources: Modi to revive quota bill", 31: "Thailand seeks river pollution proof",
            32: "Niger reports 13 soldiers killed", 33: "S. Africa: NHI process challenges fail",
            34: "Tripura votes in 16 civic bodies", 35: "Zimbabwe plans $1.3bn air cargo hub",
            36: "Cairo crash: suspect driver arrested", 37: "MK’s Phakathi wins Durban mayoralty",
            38: "Cape Town names mayoral committee"
        }
    groups = [data["stories"][13:22], data["stories"][22:30], data["stories"][30:38]]
    colw = (1200 - 32) / 3
    for col, items in enumerate(groups):
        x = 808 + col * (colw + 16)
        if col:
            d.line([(x - 8, 1544), (x - 8, 1928)], RULE)
        for row, story in enumerate(items):
            yy = 1545 + row * (43 if large else 42)
            color = data["regions"][story["region"]]
            owner = f"brief-{story['id']}"
            d.rect(x, yy + 2, 26, 23, color, radius=2)
            d.text(x + 13, yy + 18, str(story["id"]), 13, WHITE, bold=True, anchor="middle",
                   bounds=[x + 1, yy + 3, 24, 21], role="brief-number", owner=owner)
            text_width = colw - 35
            size = fit(short[story["id"]], 23 if large else 18, text_width - (2 if large else 0), 20 if large else 15.5, bold=True)
            b = [x + 32, yy, text_width + 2, 43 if large else 40]
            d.text(x + 34, yy + (21 if large else 18), short[story["id"]], size, bold=True, bounds=b, role="brief", owner=owner)
            special = story["tag"] in ("CLAIM", "FORECAST")
            label = story["source"] + " · 27 NOV"
            tail_width = text_width
            if special:
                tag_w = math.ceil(measure(story["tag"], 10.5, bold=True)) + 12
                d.pill(x + colw - tag_w, yy + (29 if large else 22), story["tag"], STATUS[story["tag"]], 10.5, 16, 6, owner=owner)
                tail_width -= tag_w + 8
            source_size = fit(label, 13.5 if large else 12.5, tail_width, 11.5 if large else 11)
            d.text(x + 34, yy + (40 if large else 36), label, source_size, SECOND, bounds=b, role="source", owner=owner)
    if not large:
        d.text(808 + colw + 16, 1923, "FIRST REPORTED TODAY ALSO COUNTS", 12, SECOND, bold=True,
               bounds=[808 + colw + 16, 1905, colw, 24])
        d.text(808 + 2 * (colw + 16), 1923, "CLAIMS AND OUTLOOKS ARE LABELLED", 12, SECOND, bold=True,
               bounds=[808 + 2 * (colw + 16), 1905, colw, 24])


def footer(d):
    d.rect(40, 1950, 1968, 74, PAPER, RULE)
    d.rect(40, 1950, 166, 74, CRIMSON)
    d.text(58, 1980, "DATE CHECK", 21, WHITE, bold=True, bounds=[54, 1960, 142, 31])
    d.text(58, 2007, "27 NOV ONLY", 15, GOLD, bold=True, bounds=[54, 1991, 142, 25])
    d.text(222, 1973, "EXCLUDED 26 NOV: Kuwait strike · Brussels summit · storm onset · Khasab mine claim", 17,
           bounds=[218, 1958, 1780, 23])
    d.text(222, 1996, "EXCLUDED 28 NOV: election outcomes. Taiwan’s vote is Saturday; Spain’s is Sunday. Neither result is claimed.",
           16, bounds=[218, 1978, 1780, 25])
    d.text(222, 2018, "Older events appear only as a new Friday disclosure or statement. Illustrations are symbolic, not photographs.",
           16, SECOND, bounds=[218, 2001, 1780, 25])
    x = 40
    legend = [("OFFICIAL", "document / result"), ("OFFICIALS", "named authority"),
              ("REPORTED", "outlet account"), ("FORECAST", "future outlook"), ("CLAIM", "unconfirmed account")]
    # The legend is above the bottom safe edge and has no box overlapping the date strip.
    for name, explanation in legend:
        pw = d.pill(x, 2029, name, STATUS[name], 10.5, 16, 7)
        d.text(x + pw + 6, 2041, explanation, 11.5, SECOND,
               bounds=[x + pw + 3, 2029, 201, 15])
        x += 390


def create_html(data):
    d = Drawing()
    d.rect(0, 0, 2048, 2048, PAPER)
    evidence = [{key: story[key] for key in ("id", "lat", "lon", "tag", "source", "reported", "url")}
                for story in data["stories"]]
    d.raw('<metadata id="story-evidence" data-evidence="' +
          escape(json.dumps(evidence, ensure_ascii=False), quote=True) + '"/>')
    masthead(d, data)
    lead_width = (1968 - 40) / 3
    for i, story in enumerate(data["stories"][:3]):
        lead_card(d, story, 40 + i * (lead_width + 20), lead_width, data["regions"][story["region"]])
    support_width = (1968 - 64) / 5
    for i, story in enumerate(data["stories"][3:13]):
        row, col = divmod(i, 5)
        support_card(d, story, 40 + col * (support_width + 16), 940 + row * 280, support_width)
    map_panel(d, data)
    briefs(d, data)
    footer(d)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048" role="img" aria-labelledby="edition-title" data-design="{DESIGN}">'
    svg += '<title id="edition-title">Friday, 27 November 2026: 38 sourced stories across seven regions</title>'
    svg += "\n".join(d.parts) + "</svg>"
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>27 November 2026</title>'
            '<style>html,body{margin:0;padding:0;width:2048px;height:2048px;background:#F7F3EB}'
            'body{display:block}svg{display:block}text{font-kerning:normal}</style></head><body>' + svg + '</body></html>')


AUDIT_JS = r"""() => {
  const errors = [], text = [];
  const root = document.querySelector('svg');
  const zone = {leads:[350,930], support:[940,1490]};
  const rect = b => ({x:b.x,y:b.y,w:b.width,h:b.height});
  for (const el of document.querySelectorAll('.audit-text')) {
    const b = rect(el.getBBox()), r = rect(el.getBoundingClientRect());
    const [x,y,w,h] = el.dataset.bounds.split(',').map(Number);
    const record = {id:el.id,text:el.textContent,role:el.dataset.role,owner:el.dataset.owner,size:Number(el.getAttribute('font-size')),family:el.getAttribute('font-family'),bbox:b,client:r,allowed:{x,y,w,h}};
    text.push(record);
    if (b.w <= 0 || b.h <= 0) errors.push({kind:'empty-text',...record});
    if (b.x < x-.35 || b.y < y-.35 || b.x+b.w > x+w+.35 || b.y+b.h > y+h+.35)
      errors.push({kind:'text-clipping',...record});
    if (r.x < 12 || r.y < 12 || r.x+r.w > 2036 || r.y+r.h > 2048)
      errors.push({kind:'page-clipping',...record});
  }
  for (let i=0; i<text.length; i++) for (let j=i+1; j<text.length; j++) {
    const a=text[i].bbox,b=text[j].bbox;
    const width=Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x);
    const height=Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y);
    if (width>.6 && height>.6) errors.push({kind:'text-overlap',a:text[i].id,b:text[j].id,aText:text[i].text,bText:text[j].text,width,height});
  }
  const cards=[];
  for (const el of document.querySelectorAll('[data-card]')) {
    const n=el.dataset.card, b=rect(el.getBBox()), image=document.querySelector(`[data-art="${n}"]`), art=rect(image.getBBox());
    const headlines=text.filter(t=>t.owner===`card-${n}` && t.role==='headline');
    const headlineTop=Math.min(...headlines.map(t=>t.bbox.y));
    const gap=headlineTop-art.y-art.h;
    const bounds=zone[el.dataset.zone], padding=Number(el.dataset.padding);
    cards.push({id:Number(n),kind:el.dataset.kind,bounds:b,image:art,gap,padding});
    if (b.y<bounds[0] || b.y+b.h>bounds[1]) errors.push({kind:'zone-escape',id:n,bounds:b});
    if (art.h!==(el.dataset.kind==='lead'?260:125)) errors.push({kind:'image-height',id:n});
    if (gap<8) errors.push({kind:'image-headline-overlap',id:n,gap});
    for (const t of text.filter(t=>t.owner===`card-${n}` && ['headline','summary','source'].includes(t.role)))
      if (t.bbox.x<b.x+12 || t.bbox.x+t.bbox.w>b.x+b.w-12) errors.push({kind:'card-padding',id:n,text:t.text});
  }
  const markers=[...document.querySelectorAll('[data-marker]')].map(el=>{
    const circle=el.querySelector('circle');
    const area=el.dataset.area || 'world', frameElement=document.querySelector(`[data-map-frame="${area}"]`);
    return {id:Number(el.dataset.marker),x:Number(circle.getAttribute('cx')),y:Number(circle.getAttribute('cy')),
      radius:Number(circle.getAttribute('r')),label:el.querySelector('text').textContent,
      frame:(el.dataset.frame || '64,1557,700,302').split(',').map(Number),area,
      actualFrame:frameElement?rect(frameElement.getBBox()):null,
      lat:Number(el.dataset.lat),lon:Number(el.dataset.lon)};
  });
  if (markers.length!==38 || markers.some((m,i)=>m.id!==i+1 || Number(m.label)!==m.id))
    errors.push({kind:'marker-ledger-mismatch'});
  for (const m of markers) {
    const [x,y,w,h]=m.frame;
    const a=m.actualFrame;
    if (a && (Math.abs(a.x-x)>.1 || Math.abs(a.y-y)>.1 || Math.abs(a.w-w)>.1 || Math.abs(a.h-h)>.1))
      errors.push({kind:'map-frame-mismatch',id:m.id});
    if (![x,y,w,h,m.x,m.y,m.radius].every(Number.isFinite) || w<=0 || h<=0 || m.radius<=0 ||
        m.x-m.radius<x || m.y-m.radius<y || m.x+m.radius>x+w || m.y+m.radius>y+h)
      errors.push({kind:'map-marker-outside',id:m.id});
  }
  for (let i=0;i<markers.length;i++) for (let j=i+1;j<markers.length;j++) {
    const a=markers[i],b=markers[j],gap=Math.hypot(a.x-b.x,a.y-b.y)-a.radius-b.radius;
    if (gap<3.95) errors.push({kind:'marker-overlap',a:a.id,b:b.id,gap});
  }
  const date=text.find(t=>t.role==='date'), rail=text.find(t=>t.text==='THE DAY IN UTC');
  if (!date || date.text!=='FRIDAY, 27 NOVEMBER 2026') errors.push({kind:'edition-date-missing'});
  if (!rail || rail.bbox.y<0 || rail.bbox.y+rail.bbox.h>340) errors.push({kind:'utc-rail-missing'});
  const clocks=['01:00','02:21','13:30','18:00'];
  if (clocks.some(clock=>!text.some(t=>t.text===clock && t.bbox.y>=312 && t.bbox.y+t.bbox.h<=340)))
    errors.push({kind:'utc-clock-missing'});
  if (text.filter(t=>t.role==='brief-number').length!==25) errors.push({kind:'brief-count'});
  let evidence=[];
  try { evidence=JSON.parse(document.querySelector('#story-evidence')?.dataset.evidence || '[]'); }
  catch { errors.push({kind:'invalid-story-evidence'}); }
  if (!Array.isArray(evidence)) evidence=[];
  if (evidence.length!==38 || evidence.some((s,i)=>s.id!==i+1 || s.reported!=='2026-11-27' || !s.url?.startsWith('https://')))
    errors.push({kind:'missing-story-evidence'});
  let sourceAttributions=0;
  for (const story of evidence) {
    const owner=story.id<=13?`card-${story.id}`:`brief-${story.id}`;
    const owned=text.filter(t=>t.owner===owner);
    const source=owned.find(t=>t.role==='source');
    if (!source || !source.text.startsWith(story.source)) errors.push({kind:'source-attribution-mismatch',id:story.id});
    else sourceAttributions++;
    const marker=markers.find(m=>m.id===story.id);
    if (!marker || marker.lat!==story.lat || marker.lon!==story.lon)
      errors.push({kind:'marker-coordinate-mismatch',id:story.id});
    if ((story.id<=13 || ['CLAIM','FORECAST'].includes(story.tag)) && !owned.some(t=>t.role==='badge' && t.text.includes(story.tag)))
      errors.push({kind:'evidence-tag-missing',id:story.id});
    if (story.id>13 && !owned.some(t=>t.role==='brief-number' && Number(t.text)===story.id))
      errors.push({kind:'brief-ledger-mismatch',id:story.id});
  }
  const qualifiers={14:['forecast','FORECAST'],16:['seen','may','FORECAST'],19:['Sources:'],23:['suspended'],
    25:['urged'],27:['Police','police'],29:['report'],30:['Sources:'],32:['reports','Ministry:'],35:['plan','FORECAST']};
  for (const [id,terms] of Object.entries(qualifiers)) {
    const copy=text.filter(t=>t.owner===`brief-${id}`).map(t=>t.text).join(' ');
    if (!terms.some(term=>copy.includes(term))) errors.push({kind:'brief-context-missing',id:Number(id)});
  }
  return {pass:errors.length===0,textCount:text.length,cardCount:cards.length,markerCount:markers.length,
    evidenceCount:evidence.length,sourceAttributions,briefContextChecks:Object.keys(qualifiers).length,
    utcRailPresent:!!rail,dateComplete:!!date && date.text==='FRIDAY, 27 NOVEMBER 2026',errors,cards,markers,text,
    canvas:rect(root.getBoundingClientRect()),fonts:{georgia:document.fonts.check('40px Georgia'),arial:document.fonts.check('20px Arial')}};
}"""


def browser_path():
    paths = [os.environ.get("CHROMIUM_PATH"),
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             shutil.which("chromium"), shutil.which("google-chrome")]
    return next((str(p) for p in paths if p and Path(p).is_file()), None)


def render(html, audit_dir, output):
    audit_dir.mkdir(parents=True, exist_ok=True)
    hashes, elapsed, reports = [], [], []
    with sync_playwright() as playwright:
        for run in (1, 2):
            began = time.perf_counter()
            browser = playwright.chromium.launch(executable_path=browser_path(), headless=True,
                       args=["--disable-gpu", "--font-render-hinting=none", "--hide-scrollbars", "--disable-extensions"])
            context = browser.new_context(viewport={"width":2048,"height":2048}, device_scale_factor=1,
                       locale="en-GB", timezone_id="UTC", color_scheme="light", reduced_motion="reduce")
            page = context.new_page()
            console_errors = []
            page.on("pageerror", lambda error: console_errors.append(str(error)))
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.goto(html.as_uri(), wait_until="load")
            page.evaluate("document.fonts.ready")
            report = page.evaluate(AUDIT_JS)
            report["consoleErrors"] = console_errors
            report["pass"] = report["pass"] and not console_errors
            reports.append(report)
            (audit_dir / f"geometry-{run}.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
            master = audit_dir / f"master-{run}.png"
            page.screenshot(path=str(master), type="png", animations="disabled", clip={"x":0,"y":0,"width":2048,"height":2048})
            browser.close()
            if not report["pass"]:
                print(json.dumps(report["errors"], indent=2, ensure_ascii=False))
                raise ValueError(f"Chromium audit failed. See {audit_dir / f'geometry-{run}.json'}")
            with Image.open(master) as image:
                candidate = image.convert("RGB").resize((1024,1024), Image.Resampling.LANCZOS)
                candidate.save(audit_dir / f"entry-{run}.png", optimize=True, compress_level=9)
                candidate.resize((300,300), Image.Resampling.LANCZOS).save(audit_dir / f"thumbnail-{run}.png", optimize=True)
            raw = (audit_dir / f"entry-{run}.png").read_bytes()
            if len(raw) >= 900_000:
                raise ValueError("PNG exceeds the user's strict 900 KB budget.")
            hashes.append(hashlib.sha256(raw).hexdigest())
            elapsed.append(round(time.perf_counter() - began, 3))
    if hashes[0] != hashes[1]:
        raise ValueError("Two independent Chromium renders produced different PNG bytes.")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes((audit_dir / "entry-1.png").read_bytes())
    result = {"pass":True,"stories":38,"illustrated":13,"briefs":25,"regions":7,"dimensions":[1024,1024],
              "bytes":output.stat().st_size,"sha256":hashes[0],"repeatSha256":hashes[1],
              "clipping":0,"overlaps":0,"consoleErrors":0,"textCount":reports[0]["textCount"],
              "minimumImageHeadlineGap":min(c["gap"] for c in reports[0]["cards"]),"zones":ZONES,
              "minimumBriefFont":min(t["size"] for t in reports[0]["text"] if t["role"]=="brief"),
              "markerCount":reports[0]["markerCount"],"dateComplete":reports[0]["dateComplete"],
               "utcRailPresent":reports[0]["utcRailPresent"],
               "evidenceCount":reports[0]["evidenceCount"],"sourceAttributions":reports[0]["sourceAttributions"],
               "briefContextChecks":reports[0]["briefContextChecks"],"design":DESIGN,
               "minimumLeadSummaryFont":min(t["size"] for t in reports[0]["text"]
                    if t["role"]=="summary" and t["owner"] in ("card-1","card-2","card-3")),
               "minimumUtcFont":min(t["size"] for t in reports[0]["text"] if t["role"] in ("utc-clock","utc-event")),
              "minimumMarkerGap":round(min(math.hypot(a["x"]-b["x"],a["y"]-b["y"])-a["radius"]-b["radius"]
                 for i,a in enumerate(reports[0]["markers"]) for b in reports[0]["markers"][i+1:]),3),
              "coldBrowserSeconds":elapsed,"browser":browser_path()}
    (audit_dir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    with zipfile.ZipFile(audit_dir / "candidate-source.zip", "w", compression=zipfile.ZIP_DEFLATED) as checkpoint:
        for path in (ROOT / "make_artwork.py", ROOT / "illustrations.py", ROOT / "cartography.py", ROOT / "stories.json"):
            checkpoint.write(path, path.name)
    print(json.dumps(result, indent=2))
    return result


def main():
    global DESIGN
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pass-name", default="BEST")
    parser.add_argument("--output", type=Path, default=ROOT / "entry.png")
    parser.add_argument("--design", choices=("anchor", "large-briefs", "explanatory", "fusion", "hardened", "edited", "geographic", "edited-geographic", "refined-geographic"), default=DESIGN)
    args = parser.parse_args()
    DESIGN = args.design
    if not args.pass_name.replace("-", "").isalnum():
        parser.error("pass-name must contain only letters, digits and hyphens")
    data = load_ledger(ROOT / "stories.json")
    work = ROOT / ".makefun-kit" / "layout-audits" / args.pass_name
    work.mkdir(parents=True, exist_ok=True)
    html = work / "edition.html"
    html.write_text(create_html(data), encoding="utf-8")
    render(html, work, args.output.resolve())


if __name__ == "__main__":
    main()
