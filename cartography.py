"""Geographic detail panels for the original Friday news map.

Each report has one numbered marker. Enlarged views share the same authored
coastlines and use declared geographic extents; no point changes its source
coordinate when its label is displaced to avoid collisions.
"""
from __future__ import annotations

import math

NAVY, LAND, WHITE, GOLD = "#0B1F33", "#4B8B6B", "#FFFCF5", "#F2CC78"
GRID, MUTED = "#29485B", "#B9CDC4"
AREAS = {
    "world": ((64, 1557, 700, 184), (-180, -60, 180, 85)),
    "europe": ((58, 1772, 340, 124), (-17, 34, 43, 60)),
    "east-asia": ((430, 1772, 334, 124), (90, 4, 148, 49)),
}


def area_for(story):
    if story["region"] == "Europe":
        return "europe"
    if story["region"] == "East Asia":
        return "east-asia"
    return "world"


def project(area, longitude, latitude):
    (left, top, width, height), (west, south, east, north) = AREAS[area]
    return (left + (longitude - west) / (east - west) * width,
            top + (north - latitude) / (north - south) * height)


def labels(stories):
    """Pack a deterministic nearest-location label set within each view."""
    occupied = {area: [] for area in AREAS}
    output = []
    for story in stories:
        area = area_for(story)
        left, top, width, height = AREAS[area][0]
        anchor_x, anchor_y = project(area, story["lon"], story["lat"])
        radius = 17.5 if story["id"] <= 13 else 13.5
        chosen = None
        for distance in range(0, 141, 2):
            options = []
            steps = 1 if distance == 0 else max(24, round(distance * math.pi))
            for step in range(steps):
                angle = math.tau * step / steps
                px = anchor_x + math.cos(angle) * distance
                py = anchor_y + math.sin(angle) * distance
                if not (left + radius <= px <= left + width - radius
                        and top + radius <= py <= top + height - radius):
                    continue
                if all(math.hypot(px - qx, py - qy) >= radius + qr + 6
                       for qx, qy, qr in occupied[area]):
                    options.append((distance, py, px))
            if options:
                _, py, px = min(options)
                chosen = (px, py)
                break
        if chosen is None:
            raise ValueError(f"No label position for story {story['id']} inside {area}")
        px, py = chosen
        occupied[area].append((px, py, radius))
        output.append((story, area, anchor_x, anchor_y, px, py, radius))
    return output


def detail_map(d, data, coastlines):
    """The caller has already drawn the 184px-high world overview."""
    for area, title in (("europe", "EUROPE · ENLARGED"), ("east-asia", "EAST ASIA · ENLARGED")):
        x, y, width, height = AREAS[area][0]
        bounds = [x, 1745, width, 22]
        d.text(x, 1761, title, 15, GOLD, bold=True, bounds=bounds)
        d.rect(x, y, width, height, NAVY, GRID,
               extra=f'data-map-frame="{area}" data-extent="{",".join(map(str, AREAS[area][1]))}"')
        d.raw(f'<defs><clipPath id="clip-{area}"><rect x="{x}" y="{y}" width="{width}" height="{height}"/></clipPath></defs>')
        d.raw(f'<g clip-path="url(#clip-{area})">')
        west, south, east, north = AREAS[area][1]
        for i in range(1, 5):
            xx = x + width * i / 5
            yy = y + height * i / 5
            d.line([(xx, y), (xx, y + height)], GRID)
            d.line([(x, yy), (x + width, yy)], GRID)
        for coast in coastlines:
            d.polygon([project(area, lon, lat) for lon, lat in coast], LAND)
        d.raw('</g>')

    plotted = labels(data["stories"])
    for story, area, ax, ay, px, py, radius in plotted:
        d.line([(ax, ay), (px, py)], "#91AF9D", 1)
        d.circle(ax, ay, 2, GOLD)
    for story, area, ax, ay, px, py, radius in plotted:
        frame, extent = AREAS[area]
        attributes = (f'data-marker="{story["id"]}" data-radius="{radius}" '
                      f'data-lat="{story["lat"]}" data-lon="{story["lon"]}" data-area="{area}" '
                      f'data-frame="{",".join(map(str, frame))}" data-extent="{",".join(map(str, extent))}"')
        d.raw(f'<g {attributes}>')
        color = data["regions"][story["region"]]
        d.circle(px, py, radius, color, WHITE, 2 if story["id"] <= 13 else 1)
        d.text(px, py + 5.5, str(story["id"]), 19 if story["id"] <= 13 else 15.5, WHITE,
               bold=True, anchor="middle", bounds=[px - radius, py - radius, radius * 2, radius * 2],
               role="map-number", owner=f"map-{story['id']}")
        d.raw('</g>')
    d.text(58, 1917, "Europe and East Asia are enlarged below the world overview.", 15, WHITE,
           bounds=[56, 1901, 716, 22])
    d.text(58, 1937, "1–13 large pins · 14–38 small dots. Lines locate reports; map is schematic.", 13, MUTED,
           bounds=[56, 1922, 716, 18])
