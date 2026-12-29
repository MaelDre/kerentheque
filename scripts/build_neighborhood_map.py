"""Build the geometry of the neighbourhood map: items/data/neighborhood_map.json.

Run by hand, in development only, when the zones change (for example if the city redraws
its neighbourhoods). Standard library only. Never imported by the application.

    python3 scripts/build_neighborhood_map.py            # writes items/data/neighborhood_map.json
    python3 scripts/build_neighborhood_map.py --preview preview.svg   # also writes a preview SVG

Sources (both under Licence Ouverte 2.0):
- the 5 neighbourhoods of Lorient, published by the Ville de Lorient on opendata56.fr;
- the outline of the neighbouring communes, from IGN ADMIN EXPRESS, served by the IGN
  Géoplateforme. The API Découpage administratif (geo.api.gouv.fr) is not used: it serves
  the same IGN shapes, but from a compilation published under ODbL.

Steps: download, project to a flat plane, crop to a frame centred on Lorient, simplify,
round to integers and write paths in SVG syntax.
"""

import argparse
import json
import math
import urllib.parse
import urllib.request
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent.parent / "items" / "data" / "neighborhood_map.json"

LORIENT_URL = (
    "https://opendata56.fr/api/explore/v2.1/catalog/datasets/"
    "decoupage-des-quartiers-ville-de-lorient/exports/geojson"
)
COMMUNES_URL = (
    "https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
    "&TYPENAMES=ADMINEXPRESS-COG-CARTO.LATEST:commune&OUTPUTFORMAT=application/json"
    "&SRSNAME=EPSG:4326&CQL_FILTER={filter}"
)

# Zones of the map, in display order of the data file. The key is the official identifier:
# "cle_interop" of the Ville de Lorient for a neighbourhood, INSEE code for a commune.
# The label position (lon, lat) is set by hand: the centroid of a commune cut by the frame
# often falls outside the frame or on a narrow part of the shape.
ZONES = [
    {"key": "56121_01", "short_name": "Centre-ville", "label": None},
    {"key": "56121_02", "short_name": "Keroman", "label": None},
    {"key": "56121_03", "short_name": "Kervénanec", "label": (-3.3859, 47.7489)},
    {"key": "56121_04", "short_name": "Keryado", "label": None},
    {"key": "56121_05", "short_name": "Kerentrech", "label": None},
    {"key": "56036", "short_name": "Caudan", "label": None},
    {"key": "56098", "short_name": "Lanester", "label": None},
    {"key": "56107", "short_name": "Larmor-Plage", "label": None},
    {"key": "56162", "short_name": "Ploemeur", "label": None},
    {"key": "56185", "short_name": "Quéven", "label": None},
]

# Frame (lon_min, lat_min, lon_max, lat_max): Lorient fully visible, neighbouring communes cut.
FRAME = (-3.445, 47.712, -3.315, 47.792)
WIDTH = 1000  # SVG units across the frame; the map is scaled by CSS anyway.
TOLERANCE = 2.0  # Douglas-Peucker tolerance, in SVG units (about 13 m with this frame).
MARGIN = 20  # Shapes are cut this far outside the frame, so the cut edge is never visible.

METRES_PER_DEGREE_LAT = 110_570
METRES_PER_DEGREE_LON = 111_320 * math.cos(math.radians((FRAME[1] + FRAME[3]) / 2))
SCALE = WIDTH / ((FRAME[2] - FRAME[0]) * METRES_PER_DEGREE_LON)  # SVG units per metre
HEIGHT = round((FRAME[3] - FRAME[1]) * METRES_PER_DEGREE_LAT * SCALE)


def fetch_json(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def download_features():
    """Return {key: (official name, geometry)} for every zone of ZONES."""
    features = {}
    for feature in fetch_json(LORIENT_URL)["features"]:
        properties = feature["properties"]
        features[properties["cle_interop"]] = (properties["nom"], feature["geometry"])
    codes = ",".join(f"'{zone['key']}'" for zone in ZONES if "_" not in zone["key"])
    url = COMMUNES_URL.format(filter=urllib.parse.quote(f"code_insee IN ({codes})"))
    for feature in fetch_json(url)["features"]:
        properties = feature["properties"]
        features[properties["code_insee"]] = (properties["nom_officiel"], feature["geometry"])
    missing = {zone["key"] for zone in ZONES} - features.keys()
    if missing:
        raise SystemExit(f"Zones missing from the sources: {sorted(missing)}")
    return features


def project(lon, lat):
    """Equirectangular projection, accurate enough over 20 km. Origin at the top-left of the frame."""
    x = (lon - FRAME[0]) * METRES_PER_DEGREE_LON * SCALE
    y = (FRAME[3] - lat) * METRES_PER_DEGREE_LAT * SCALE
    return x, y


def rings_of(geometry):
    """Every ring (outer boundaries and holes) of a Polygon or MultiPolygon."""
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    return [ring for polygon in polygons for ring in polygon]


def clip_to_rectangle(points, left, top, right, bottom):
    """Sutherland-Hodgman clipping of a closed ring by a rectangle."""

    def clip(points, inside, intersect):
        result = []
        for index, current in enumerate(points):
            previous = points[index - 1]
            if inside(current):
                if not inside(previous):
                    result.append(intersect(previous, current))
                result.append(current)
            elif inside(previous):
                result.append(intersect(previous, current))
        return result

    def at_x(x):
        return lambda a, b: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))

    def at_y(y):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)

    for inside, intersect in [
        (lambda p: p[0] >= left, at_x(left)),
        (lambda p: p[0] <= right, at_x(right)),
        (lambda p: p[1] >= top, at_y(top)),
        (lambda p: p[1] <= bottom, at_y(bottom)),
    ]:
        if not points:
            break
        points = clip(points, inside, intersect)
    return points


def simplify(points, tolerance):
    """Douglas-Peucker simplification of an open polyline (iterative, to avoid deep recursion)."""
    if len(points) < 3:
        return points
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        start, end = stack.pop()
        (x1, y1), (x2, y2) = points[start], points[end]
        length = math.hypot(x2 - x1, y2 - y1)
        farthest, distance = None, tolerance
        for index in range(start + 1, end):
            x, y = points[index]
            if length:
                d = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / length
            else:
                d = math.hypot(x - x1, y - y1)
            if d > distance:
                farthest, distance = index, d
        if farthest is not None:
            keep[farthest] = True
            stack += [(start, farthest), (farthest, end)]
    return [point for point, kept in zip(points, keep) if kept]


def ring_to_path(ring):
    """Project, cut and simplify one ring; return its SVG path data, or "" if nothing is left."""
    points = [project(lon, lat) for lon, lat in ring[:-1]]  # GeoJSON rings repeat their first point
    points = clip_to_rectangle(points, -MARGIN, -MARGIN, WIDTH + MARGIN, HEIGHT + MARGIN)
    if len(points) < 3:
        return ""
    # Simplify as an open line from the first point back to itself, so the closing edge is kept.
    points = simplify(points + [points[0]], TOLERANCE)[:-1]
    rounded = []
    for x, y in points:
        point = (round(x), round(y))
        if not rounded or point != rounded[-1]:
            rounded.append(point)
    if len(rounded) < 3:
        return ""
    return "M" + "L".join(f"{x} {y}" for x, y in rounded) + "Z"


def visible_centroid(geometry):
    """Area centroid of the part of the shape inside the frame, in SVG units."""
    total_area = total_x = total_y = 0.0
    for ring in rings_of(geometry):
        points = clip_to_rectangle([project(lon, lat) for lon, lat in ring[:-1]], 0, 0, WIDTH, HEIGHT)
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            cross = x1 * y2 - x2 * y1
            total_area += cross
            total_x += (x1 + x2) * cross
            total_y += (y1 + y2) * cross
    if not total_area:
        raise SystemExit("A zone has no visible part inside the frame.")
    return total_x / (3 * total_area), total_y / (3 * total_area)


def build():
    features = download_features()
    zones = []
    for zone in ZONES:
        name, geometry = features[zone["key"]]
        path = "".join(ring_to_path(ring) for ring in rings_of(geometry))
        if not path:
            raise SystemExit(f"Zone {zone['key']} ({name}) has no visible part inside the frame.")
        label_x, label_y = project(*zone["label"]) if zone["label"] else visible_centroid(geometry)
        zones.append({
            "key": zone["key"],
            "name": name,
            "short_name": zone["short_name"],
            "d": path,
            "label_x": round(label_x),
            "label_y": round(label_y),
        })
    return {
        "_comment": "Generated by scripts/build_neighborhood_map.py: do not edit by hand.",
        "sources": "Contours : Ville de Lorient, IGN — Licence Ouverte 2.0",
        "view_box": f"0 0 {WIDTH} {HEIGHT}",
        "zones": zones,
    }


def preview_svg(data):
    """Standalone SVG with every label, to check the frame and the label positions."""
    shapes = "".join(
        f'<path d="{zone["d"]}" fill="#d6eef6" stroke="#5f7b8a" stroke-width="2"/>' for zone in data["zones"]
    )
    labels = "".join(
        f'<text x="{zone["label_x"]}" y="{zone["label_y"]}" text-anchor="middle" font-size="22">'
        f'<tspan x="{zone["label_x"]}">{zone["short_name"]}</tspan>'
        f'<tspan x="{zone["label_x"]}" dy="30" font-size="30" font-weight="bold">12</tspan></text>'
        for zone in data["zones"]
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{data["view_box"]}" style="background:#f8f5ee">'
        f"{shapes}{labels}</svg>"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--preview", type=Path, help="also write a standalone preview SVG")
    args = parser.parse_args()

    data = build()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {args.output} ({args.output.stat().st_size} bytes, {len(data['zones'])} zones)")
    if args.preview:
        args.preview.write_text(preview_svg(data), encoding="utf-8")
        print(f"Wrote {args.preview}")


if __name__ == "__main__":
    main()
