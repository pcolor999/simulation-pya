#!/usr/bin/env python3
"""Read stock_data.csv and render an animated SVG timeline of the three stocks.

The animation reveals each price line from left to right, moves a marker along
every series, and sweeps a playhead across a shared date axis.  It uses only the
Python standard library and SVG SMIL/CSS animation, so no extra packages are
required.
"""

import argparse
import csv
import math
from xml.sax.saxutils import escape

WIDTH = 1200
HEIGHT = 620
MARGIN_LEFT = 80
MARGIN_RIGHT = 160
MARGIN_TOP = 70
MARGIN_BOTTOM = 90
DURATION = 20

COLORS = {
    "LOW1": "#2e7d32",
    "MID3": "#1565c0",
    "HIGH7": "#c62828",
}
FALLBACK_COLORS = ["#2e7d32", "#1565c0", "#c62828", "#6a1b9a", "#ef6c00"]


def read_series(path):
    """Return an ordered mapping ticker -> list of rows, sorted by date."""
    series = {}
    with open(path, newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            series.setdefault(row["ticker"], []).append(row)

    for rows in series.values():
        rows.sort(key=lambda item: item["date"])
    return series


def nice_bounds(values):
    low = min(values)
    high = max(values)
    if math.isclose(low, high):
        low, high = low * 0.95, high * 1.05
    pad = (high - low) * 0.08
    return low - pad, high + pad


def build_svg(series, duration):
    dates = sorted({row["date"] for rows in series.values() for row in rows})
    closes = [float(row["close"]) for rows in series.values() for row in rows]
    y_min, y_max = nice_bounds(closes)

    plot_left = MARGIN_LEFT
    plot_top = MARGIN_TOP
    plot_width = WIDTH - MARGIN_LEFT - MARGIN_RIGHT
    plot_height = HEIGHT - MARGIN_TOP - MARGIN_BOTTOM
    count = max(len(dates) - 1, 1)

    date_index = {date: index for index, date in enumerate(dates)}

    def x_pos(index):
        return plot_left + (index / count) * plot_width

    def y_pos(value):
        ratio = (value - y_min) / (y_max - y_min)
        return plot_top + (1 - ratio) * plot_height

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
            f'height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">'
        ),
        "<defs>",
        "<style>",
        "text { font-family: 'Helvetica Neue', Arial, sans-serif; }",
        ".title { font-size: 22px; font-weight: 700; fill: #1f2933; }",
        ".subtitle { font-size: 13px; fill: #616e7c; }",
        ".axis { stroke: #cbd2d9; stroke-width: 1; }",
        ".grid { stroke: #e4e7eb; stroke-width: 1; }",
        ".tick { font-size: 12px; fill: #7b8794; }",
        ".legend { font-size: 14px; fill: #323f4b; }",
        ".series { fill: none; stroke-width: 2.5; stroke-linecap: round; "
        "stroke-linejoin: round; }",
        "</style>",
        "</defs>",
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#ffffff"/>',
        '<text class="title" x="40" y="38">Stock Price Timeline</text>',
        (
            f'<text class="subtitle" x="40" y="58">'
            f"{len(series)} simulated stocks over {len(dates)} trading days"
            "</text>"
        ),
    ]

    for step in range(6):
        value = y_min + (y_max - y_min) * step / 5
        y = y_pos(value)
        parts.append(
            f'<line class="grid" x1="{plot_left:.1f}" y1="{y:.1f}" '
            f'x2="{plot_left + plot_width:.1f}" y2="{y:.1f}"/>'
        )
        parts.append(
            f'<text class="tick" x="{plot_left - 12:.1f}" y="{y + 4:.1f}" '
            f'text-anchor="end">{value:.2f}</text>'
        )

    parts.append(
        f'<line class="axis" x1="{plot_left}" y1="{plot_top + plot_height}" '
        f'x2="{plot_left + plot_width}" y2="{plot_top + plot_height}"/>'
    )

    tick_count = min(8, len(dates))
    for step in range(tick_count):
        index = round(step * count / max(tick_count - 1, 1))
        x = x_pos(index)
        parts.append(
            f'<line class="axis" x1="{x:.1f}" y1="{plot_top + plot_height}" '
            f'x2="{x:.1f}" y2="{plot_top + plot_height + 6}"/>'
        )
        parts.append(
            f'<text class="tick" x="{x:.1f}" '
            f'y="{plot_top + plot_height + 22}" text-anchor="middle">'
            f"{escape(dates[index])}</text>"
        )

    for position, (ticker, rows) in enumerate(series.items()):
        color = COLORS.get(ticker) or FALLBACK_COLORS[
            position % len(FALLBACK_COLORS)
        ]
        points = [
            (x_pos(date_index[row["date"]]), y_pos(float(row["close"])))
            for row in rows
        ]
        path_data = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in points)

        parts.append(
            f'<path class="series" d="{path_data}" stroke="{color}" '
            'pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
            f'<animate attributeName="stroke-dashoffset" from="1" to="0" '
            f'dur="{duration}s" repeatCount="indefinite"/>'
            "</path>"
        )
        parts.append(
            f'<circle r="5" fill="{color}" stroke="#ffffff" stroke-width="2">'
            f'<animateMotion dur="{duration}s" repeatCount="indefinite" '
            f'path="{path_data}"/>'
            "</circle>"
        )

        limit = rows[0].get("limit_pct", "?")
        legend_y = MARGIN_TOP + position * 26
        legend_x = plot_left + plot_width + 30
        parts.append(
            f'<line x1="{legend_x}" y1="{legend_y}" x2="{legend_x + 26}" '
            f'y2="{legend_y}" stroke="{color}" stroke-width="3"/>'
        )
        parts.append(
            f'<text class="legend" x="{legend_x + 34}" y="{legend_y + 5}">'
            f"{escape(ticker)} (+/-{escape(str(limit))}%)</text>"
        )

    parts.append(
        f'<line x1="{plot_left}" y1="{plot_top}" x2="{plot_left}" '
        f'y2="{plot_top + plot_height}" stroke="#9aa5b1" stroke-width="1.5" '
        'opacity="0.7">'
        f'<animate attributeName="transform" attributeType="XML" '
        f'type="translate" from="0 0" to="{plot_width} 0" '
        f'dur="{duration}s" repeatCount="indefinite"/>'
        "</line>"
    )

    parts.append("</svg>")
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser(
        description="Render an animated SVG timeline from stock_data.csv."
    )
    parser.add_argument(
        "-i", "--input", default="stock_data.csv", help="input CSV file"
    )
    parser.add_argument(
        "-o",
        "--output",
        default="stock_animation.svg",
        help="output animated SVG file",
    )
    parser.add_argument(
        "-d",
        "--duration",
        type=float,
        default=DURATION,
        help="animation loop duration in seconds",
    )
    args = parser.parse_args()

    series = read_series(args.input)
    if not series:
        raise SystemExit(f"No data found in {args.input}")

    svg = build_svg(series, args.duration)
    with open(args.output, "w") as svg_file:
        svg_file.write(svg)

    print(f"Wrote animated SVG to {args.output}")


if __name__ == "__main__":
    main()
