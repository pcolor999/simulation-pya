#!/usr/bin/env python3
"""Render interactive Plotly charts from stock_data.csv.

This script accompanies PLOTLY.md and shows how to turn the simulated stock
dataset into an interactive line chart or a candlestick (OHLC) chart.  The
result is a self-contained HTML file that opens in any browser.
"""

import argparse
import csv
from collections import OrderedDict

COLORS = {
    "LOW1": "#2e7d32",
    "MID3": "#1565c0",
    "HIGH7": "#c62828",
}
FALLBACK_COLORS = ["#2e7d32", "#1565c0", "#c62828", "#6a1b9a", "#ef6c00"]


def read_series(path):
    """Return an ordered mapping ticker -> list of rows, sorted by date."""
    series = OrderedDict()
    with open(path, newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            series.setdefault(row["ticker"], []).append(row)

    for rows in series.values():
        rows.sort(key=lambda item: item["date"])
    return series


def import_plotly():
    """Import plotly.graph_objects with a friendly install hint."""
    try:
        import plotly.graph_objects as go
    except ImportError as exc:
        raise SystemExit(
            "Plotly is required for this example. Install it with:\n"
            "    pip install plotly"
        ) from exc
    return go


def color_for(ticker, position):
    return COLORS.get(ticker) or FALLBACK_COLORS[position % len(FALLBACK_COLORS)]


def build_line_figure(series):
    """Build an interactive multi-series line chart of closing prices."""
    go = import_plotly()
    fig = go.Figure()

    for position, (ticker, rows) in enumerate(series.items()):
        limit = rows[0].get("limit_pct", "?")
        fig.add_trace(
            go.Scatter(
                x=[row["date"] for row in rows],
                y=[float(row["close"]) for row in rows],
                mode="lines",
                name=f"{ticker} (+/-{limit}%)",
                line={"color": color_for(ticker, position), "width": 2.5},
                hovertemplate=(
                    "%{x}<br>close: %{y:.2f}<extra>%{fullData.name}</extra>"
                ),
            )
        )

    fig.update_layout(
        title="Simulated Stock Prices with Daily Price Limits",
        xaxis_title="Date",
        yaxis_title="Close Price",
        hovermode="x unified",
        template="plotly_white",
        legend={"title": "Ticker"},
    )
    return fig


def build_candlestick_figure(series, ticker=None):
    """Build a candlestick (OHLC) chart for a single ticker."""
    go = import_plotly()
    if ticker is None:
        ticker = next(iter(series))
    if ticker not in series:
        raise SystemExit(
            f"Unknown ticker {ticker!r}; choose from: {', '.join(series)}"
        )

    rows = series[ticker]
    fig = go.Figure(
        data=[
            go.Candlestick(
                x=[row["date"] for row in rows],
                open=[float(row["open"]) for row in rows],
                high=[float(row["high"]) for row in rows],
                low=[float(row["low"]) for row in rows],
                close=[float(row["close"]) for row in rows],
                name=ticker,
                increasing_line_color="#2e7d32",
                decreasing_line_color="#c62828",
            )
        ]
    )
    fig.update_layout(
        title=f"{ticker} OHLC Candlestick",
        xaxis_title="Date",
        yaxis_title="Price",
        xaxis_rangeslider_visible=False,
        template="plotly_white",
    )
    return fig


def main():
    parser = argparse.ArgumentParser(
        description="Render interactive Plotly charts from stock_data.csv."
    )
    parser.add_argument(
        "-i", "--input", default="stock_data.csv", help="input CSV file"
    )
    parser.add_argument(
        "-o",
        "--output",
        default="stock_plotly.html",
        help="output HTML file",
    )
    parser.add_argument(
        "-k",
        "--kind",
        choices=["line", "candlestick"],
        default="line",
        help="chart type to render",
    )
    parser.add_argument(
        "-t",
        "--ticker",
        default=None,
        help="ticker for the candlestick chart (default: first ticker)",
    )
    args = parser.parse_args()

    series = read_series(args.input)
    if not series:
        raise SystemExit(f"No data found in {args.input}")

    if args.kind == "candlestick":
        fig = build_candlestick_figure(series, args.ticker)
    else:
        fig = build_line_figure(series)

    fig.write_html(args.output, include_plotlyjs="cdn")
    print(f"Wrote interactive chart to {args.output}")


if __name__ == "__main__":
    main()
