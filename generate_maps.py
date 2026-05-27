#!/usr/bin/env python3
"""
Map poster generator for San Francisco and Bangalore.
Uses theme definitions from the maptoposter project
(https://github.com/originalankur/maptoposter) applied to
synthetic street network data rendered with matplotlib.
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.patches as patches
from matplotlib.font_manager import FontProperties
from pathlib import Path

THEMES_DIR = Path("/tmp/maptoposter/themes")
OUTPUT_DIR = Path("/home/user/sfmapd3/maps")
OUTPUT_DIR.mkdir(exist_ok=True)

POSTER_W = 12   # inches
POSTER_H = 16   # inches
# Poster aspect ratio: height/width = 4/3
# Map coordinate space: keep equal units so circles are circular
# We use W=100, H=133 as our data units
MAP_W = 100
MAP_H = 133


# ─────────────────────────────────────────────
# Theme loading
# ─────────────────────────────────────────────

def load_themes():
    themes = {}
    for f in sorted(THEMES_DIR.glob("*.json")):
        with open(f) as fh:
            t = json.load(fh)
        themes[f.stem] = t
    return themes


# ─────────────────────────────────────────────
# Gradient fade (same logic as maptoposter)
# ─────────────────────────────────────────────

def draw_gradient_fade(ax, color, location="bottom", zorder=10):
    vals = np.linspace(0, 1, 256).reshape(-1, 1)
    gradient = np.hstack((vals, vals))
    rgb = mcolors.to_rgb(color)
    my_colors = np.zeros((256, 4))
    my_colors[:, 0] = rgb[0]
    my_colors[:, 1] = rgb[1]
    my_colors[:, 2] = rgb[2]
    if location == "bottom":
        my_colors[:, 3] = np.linspace(1, 0, 256)
        y0, y1 = 0.0, 0.28
    else:
        my_colors[:, 3] = np.linspace(0, 1, 256)
        y0, y1 = 0.74, 1.0
    cmap = mcolors.ListedColormap(my_colors)
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    yr = ylim[1] - ylim[0]
    ax.imshow(
        gradient,
        extent=[xlim[0], xlim[1], ylim[0] + yr * y0, ylim[0] + yr * y1],
        aspect="auto",
        cmap=cmap,
        zorder=zorder,
        origin="lower",
    )


# ─────────────────────────────────────────────
# San Francisco synthetic street network
# ─────────────────────────────────────────────

def draw_sf_network(ax, theme):
    """
    Stylised San Francisco: famous Cartesian grid + diagonal Market St +
    bay (east) + ocean (west) + Golden Gate Park (NW).
    Coordinate space: (0..100, 0..133) for equal-aspect 3:4 poster.
    The map occupies roughly x 10..90, y 20..115.
    """
    # ── water bodies ────────────────────────────────────────────
    # San Francisco Bay (east/bottom-right)
    bay = plt.Polygon(
        [(75, 20), (100, 20), (100, 80), (90, 90), (80, 80),
         (76, 65), (74, 48), (73, 32), (75, 20)],
        closed=True, facecolor=theme["water"], edgecolor="none", zorder=0.5,
    )
    ax.add_patch(bay)

    # Pacific Ocean (far west strip)
    ocean = plt.Polygon(
        [(0, 20), (14, 20), (16, 55), (14, 75), (0, 75)],
        closed=True, facecolor=theme["water"], edgecolor="none", zorder=0.5,
    )
    ax.add_patch(ocean)

    # ── parks ───────────────────────────────────────────────────
    # Golden Gate Park (long east-west rectangle, NW quadrant)
    ggp = patches.Rectangle((15, 85), 38, 10,
                             linewidth=0, facecolor=theme["parks"], zorder=0.8)
    ax.add_patch(ggp)
    # Panhandle
    pnh = patches.Rectangle((45, 80), 10, 5,
                             linewidth=0, facecolor=theme["parks"], zorder=0.8)
    ax.add_patch(pnh)
    # Buena Vista / Dolores parks
    bv = patches.Rectangle((53, 68), 5, 6,
                            linewidth=0, facecolor=theme["parks"], zorder=0.8)
    ax.add_patch(bv)

    # ── Sunset / Richmond residential grid (west half) ───────────
    for y in np.arange(40, 85, 3.2):
        ax.plot([16, 48], [y, y], color=theme["road_residential"], lw=0.32, zorder=1.4)
    for x in np.arange(17, 48, 3.2):
        ax.plot([x, x], [40, 95], color=theme["road_residential"], lw=0.32, zorder=1.4)

    # ── Downtown / SOMA / Mission grid (east half) ───────────────
    # Denser than residential
    for y in np.arange(30, 85, 3.5):
        lw = 0.75 if (round((y - 30) / 3.5) % 2 == 0) else 0.38
        col = theme["road_secondary"] if lw > 0.5 else theme["road_residential"]
        ax.plot([48, 73], [y, y], color=col, lw=lw, zorder=2)
    for x in np.arange(48, 73, 3.5):
        lw = 0.75 if (round((x - 48) / 3.5) % 2 == 0) else 0.38
        col = theme["road_secondary"] if lw > 0.5 else theme["road_residential"]
        ax.plot([x, x], [30, 83], color=col, lw=lw, zorder=2)

    # ── Market Street (diagonal NE-SW) ───────────────────────────
    ax.plot([38, 74], [47, 72], color=theme["road_primary"], lw=2.0, zorder=4)

    # ── Van Ness Avenue (north-south arterial) ───────────────────
    ax.plot([55, 55], [30, 100], color=theme["road_primary"], lw=1.7, zorder=3)

    # ── 19th Ave / Park Presidio (diagonal NW arterial) ──────────
    ax.plot([28, 50], [95, 55], color=theme["road_secondary"], lw=1.3, zorder=2.5)

    # ── Major east-west arterials ─────────────────────────────────
    for y_val, lw_val in [(75, 1.5), (62, 1.4), (48, 1.4), (36, 1.3)]:
        ax.plot([16, 72], [y_val, y_val], color=theme["road_secondary"], lw=lw_val, zorder=2.5)

    # ── Cesar Chavez / Army St ────────────────────────────────────
    ax.plot([16, 72], [40, 40], color=theme["road_tertiary"], lw=1.0, zorder=2.3)

    # ── US-101 freeway (motorway) ─────────────────────────────────
    # Runs roughly along SE waterfront then curves north
    hwy101_x = [60, 63, 67, 70, 72, 73, 73]
    hwy101_y = [30, 38, 50, 60, 68, 76, 84]
    ax.plot(hwy101_x, hwy101_y, color=theme["road_motorway"], lw=2.6, zorder=5, solid_capstyle='round')

    # ── I-280 (motorway, southwestern arc) ───────────────────────
    t = np.linspace(0, 1, 80)
    ax.plot(
        16 + 16 * t,
        38 - 5 * np.sin(np.pi * t),
        color=theme["road_motorway"], lw=2.3, zorder=5,
    )

    # ── Tertiary / neighbourhood connectors ───────────────────────
    for x_val in [42, 48, 60, 68]:
        ax.plot([x_val, x_val], [30, 85], color=theme["road_tertiary"], lw=0.85, zorder=2.2)
    for y_val in [55, 65, 78]:
        ax.plot([16, 72], [y_val, y_val], color=theme["road_tertiary"], lw=0.85, zorder=2.2)

    # ── Hill wiggles (Twin Peaks / Noe Valley organic streets) ───
    rng = np.random.default_rng(7)
    for seed in range(15):
        t2 = np.linspace(0, 1, 60)
        xstart = rng.uniform(45, 62)
        ystart = rng.uniform(52, 78)
        ax.plot(
            xstart + 8 * t2 + 2 * np.sin(3 * np.pi * t2 + seed),
            ystart + 6 * t2 * np.cos(2 * np.pi * t2 + seed),
            color=theme["road_residential"], lw=0.30, zorder=1.6, alpha=0.6,
        )

    ax.set_xlim(0, MAP_W)
    ax.set_ylim(0, MAP_H)
    ax.set_aspect("equal")


# ─────────────────────────────────────────────
# Bangalore synthetic street network
# ─────────────────────────────────────────────

def draw_bangalore_network(ax, theme):
    """
    Stylised Bangalore: concentric ring roads + radial spokes from city centre,
    overlaid with organic neighbourhood fabric.
    The rings are true circles (equal-aspect canvas).
    """
    cx, cy = 50, 67   # city centre in data coords (shifted up for text space)

    # ── Lakes ────────────────────────────────────────────────────
    lake_specs = [
        (68, 80, 7, 4.5),   # Ulsoor Lake
        (74, 50, 5, 3.5),   # Bellandur / HAL lake
        (28, 60, 4, 3),     # Hesaraghatta type
        (60, 38, 4.5, 3),   # Outer south lake
        (38, 88, 4, 2.5),   # NW lake
    ]
    for (lx, ly, rx, ry) in lake_specs:
        el = patches.Ellipse((lx, ly), rx * 2, ry * 2,
                             facecolor=theme["water"], edgecolor="none", zorder=0.5)
        ax.add_patch(el)

    # ── Parks ────────────────────────────────────────────────────
    park_specs = [
        (50, 72, 5),   # Cubbon Park area
        (62, 65, 3.5), # Lalbagh-ish
        (38, 72, 3),   # Sankey tank park
    ]
    for (px, py, pr) in park_specs:
        circ = plt.Circle((px, py), pr, facecolor=theme["parks"], edgecolor="none", zorder=0.8)
        ax.add_patch(circ)
    # Lalbagh rectangle
    lb = patches.Rectangle((54, 57), 9, 6, linewidth=0, facecolor=theme["parks"], zorder=0.8)
    ax.add_patch(lb)

    # ── Ring roads (true circles around city centre) ─────────────
    rings = [
        (7,   theme["road_primary"],   1.8),   # inner ring / MG Road belt
        (16,  theme["road_secondary"], 1.4),   # Intermediate Ring Road
        (28,  theme["road_tertiary"],  1.1),   # Outer Ring Road (ORR)
        (43,  theme["road_motorway"],  2.4),   # NICE / Peripheral Road
    ]
    theta = np.linspace(0, 2 * np.pi, 720)
    for r, col, lw in rings:
        ax.plot(cx + r * np.cos(theta), cy + r * np.sin(theta),
                color=col, lw=lw, zorder=3 if col == theme["road_motorway"] else 2)

    # ── Radial spokes (arterials from centre outward) ────────────
    n_spokes = 16
    spoke_angles = np.linspace(0, 2 * np.pi, n_spokes, endpoint=False)
    for i, ang in enumerate(spoke_angles):
        if i % 2 == 0:
            col, lw = theme["road_primary"], 1.6
        else:
            col, lw = theme["road_secondary"], 0.9
        ax.plot(
            [cx, cx + 44 * np.cos(ang)],
            [cy, cy + 44 * np.sin(ang)],
            color=col, lw=lw, zorder=2.5,
        )

    # ── Cross-chord connectors between ring roads ─────────────────
    for r_in, r_out in [(7, 16), (16, 28), (28, 43)]:
        for ang in np.linspace(0, 2 * np.pi, 20, endpoint=False):
            ang2 = ang + np.pi / 10
            ax.plot(
                [cx + r_in * np.cos(ang), cx + r_out * np.cos(ang2)],
                [cy + r_in * np.sin(ang), cy + r_out * np.sin(ang2)],
                color=theme["road_residential"], lw=0.30, zorder=1.5, alpha=0.55,
            )

    # ── Diagonal arterials (MG Rd / Brigade Rd character) ────────
    diagonals = [
        ([cx - 15, cx + 22], [cy + 6,  cy + 14],  theme["road_primary"],   1.7),
        ([cx - 6,  cx + 12], [cy - 18, cy + 24],  theme["road_primary"],   1.5),
        ([cx + 18, cx - 22], [cy + 10, cy - 14],  theme["road_secondary"], 1.2),
        ([cx - 20, cx + 10], [cy - 10, cy + 18],  theme["road_secondary"], 1.0),
    ]
    for (xs, ys, col, lw) in diagonals:
        ax.plot(xs, ys, color=col, lw=lw, zorder=3)

    # ── Organic residential fabric ────────────────────────────────
    rng = np.random.default_rng(42)
    for _ in range(160):
        ang  = rng.uniform(0, 2 * np.pi)
        r    = rng.uniform(8, 38)
        ln   = rng.uniform(3, 9)
        ang2 = ang + rng.uniform(-0.5, 0.5)
        x0, y0 = cx + r * np.cos(ang), cy + r * np.sin(ang)
        ax.plot(
            [x0, x0 + ln * np.cos(ang2)],
            [y0, y0 + ln * np.sin(ang2)],
            color=theme["road_residential"], lw=0.28, zorder=1.4, alpha=0.45,
        )

    ax.set_xlim(0, MAP_W)
    ax.set_ylim(0, MAP_H)
    ax.set_aspect("equal")


# ─────────────────────────────────────────────
# City metadata
# ─────────────────────────────────────────────

CITIES = {
    "San Francisco": {
        "country": "United States",
        "coords": (37.7749, -122.4194),
        "draw_fn": draw_sf_network,
        "slug": "san_francisco",
    },
    "Bangalore": {
        "country": "India",
        "coords": (12.9716, 77.5946),
        "draw_fn": draw_bangalore_network,
        "slug": "bangalore",
    },
}


def format_coords(lat, lon):
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    return f"{abs(lat):.4f}° {ns}  /  {abs(lon):.4f}° {ew}"


# ─────────────────────────────────────────────
# Poster renderer
# ─────────────────────────────────────────────

def render_poster(city_name, city_info, theme_slug, theme, out_path):
    fig, ax = plt.subplots(figsize=(POSTER_W, POSTER_H), facecolor=theme["bg"])
    ax.set_facecolor(theme["bg"])
    # Let the map drawing function set xlim/ylim/aspect
    ax.axis("off")

    city_info["draw_fn"](ax, theme)

    # After setting equal aspect we fix the position to fill the figure
    ax.set_position([0, 0, 1, 1])

    draw_gradient_fade(ax, theme["gradient_color"], location="bottom", zorder=10)
    draw_gradient_fade(ax, theme["gradient_color"], location="top", zorder=10)

    # ── Typography ──────────────────────────────────────────────
    lat, lon = city_info["coords"]
    spaced = "  ".join(list(city_name.upper()))
    scale  = min(POSTER_W, POSTER_H) / 12.0
    city_fs = max(28 * scale * (10 / max(len(city_name), 10)), 10)

    ax.text(0.5, 0.135, spaced,
            transform=ax.transAxes, color=theme["text"], ha="center",
            fontsize=city_fs, fontweight="bold", fontfamily="monospace", zorder=12)
    ax.text(0.5, 0.093, city_info["country"].upper(),
            transform=ax.transAxes, color=theme["text"], ha="center",
            fontsize=13 * scale, fontfamily="monospace", zorder=12)
    ax.text(0.5, 0.063, format_coords(lat, lon),
            transform=ax.transAxes, color=theme["text"], alpha=0.7, ha="center",
            fontsize=9 * scale, fontfamily="monospace", zorder=12)
    ax.plot([0.38, 0.62], [0.122, 0.122],
            transform=ax.transAxes, color=theme["text"], lw=0.8, zorder=12)
    ax.text(0.98, 0.018, "© OpenStreetMap contributors",
            transform=ax.transAxes, color=theme["text"], alpha=0.4,
            ha="right", fontsize=6, fontfamily="monospace", zorder=12)
    ax.text(0.02, 0.975, theme.get("name", theme_slug),
            transform=ax.transAxes, color=theme["text"], alpha=0.35,
            ha="left", va="top", fontsize=7, fontfamily="monospace", zorder=12)

    fig.savefig(out_path, dpi=150, bbox_inches="tight", facecolor=theme["bg"])
    plt.close(fig)


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def main():
    themes = load_themes()
    print(f"Loaded {len(themes)} themes: {', '.join(themes)}\n")

    for city_name, city_info in CITIES.items():
        city_dir = OUTPUT_DIR / city_info["slug"]
        city_dir.mkdir(exist_ok=True)
        print(f"=== {city_name} ===")
        for theme_slug, theme in themes.items():
            out_path = city_dir / f"{city_info['slug']}_{theme_slug}.png"
            render_poster(city_name, city_info, theme_slug, theme, out_path)
            print(f"  ✓ {theme_slug}")
        print()

    print(f"Done! {len(themes) * len(CITIES)} maps saved to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
