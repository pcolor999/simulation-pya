#!/usr/bin/env python3
"""Generate a CSV dataset of three simulated stocks with daily price limits."""

import argparse
import csv
import random
from datetime import date, datetime, timedelta

STOCKS = [
    {"ticker": "LOW1", "name": "Low Volatility", "limit": 0.01, "price": 100.0},
    {"ticker": "MID3", "name": "Medium Volatility", "limit": 0.03, "price": 100.0},
    {"ticker": "HIGH7", "name": "High Volatility", "limit": 0.07, "price": 100.0},
]

FIELDS = [
    "date",
    "ticker",
    "name",
    "open",
    "high",
    "low",
    "close",
    "change_pct",
    "limit_pct",
]


def simulate_stock(stock, days, start_date, rng):
    rows = []
    prev_close = stock["price"]
    limit = stock["limit"]

    for day in range(days):
        current_date = start_date + timedelta(days=day)

        gap = rng.uniform(-limit / 2, limit / 2)
        open_price = prev_close * (1 + gap)

        if day == 0:
            change = 0.0
        else:
            change = rng.uniform(-limit, limit)
        close_price = prev_close * (1 + change)

        high_price = max(open_price, close_price) * (1 + rng.uniform(0, limit / 2))
        low_price = min(open_price, close_price) * (1 - rng.uniform(0, limit / 2))

        upper_limit = prev_close * (1 + limit)
        lower_limit = prev_close * (1 - limit)
        high_price = min(high_price, upper_limit)
        low_price = max(low_price, lower_limit)

        rows.append(
            {
                "date": current_date.isoformat(),
                "ticker": stock["ticker"],
                "name": stock["name"],
                "open": round(open_price, 2),
                "high": round(high_price, 2),
                "low": round(low_price, 2),
                "close": round(close_price, 2),
                "change_pct": round(change * 100, 2),
                "limit_pct": round(limit * 100, 2),
            }
        )

        prev_close = close_price

    return rows


def generate(output, days=200, seed=None, start_date=None):
    rng = random.Random(seed)
    if start_date is None:
        start_date = date.today()

    rows = []
    for stock in STOCKS:
        rows.extend(simulate_stock(stock, days, start_date, rng))

    with open(output, "w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    return rows


def plot(rows, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    series = {}
    for row in rows:
        series.setdefault(row["ticker"], []).append(row)

    fig, ax = plt.subplots(figsize=(12, 6))
    for ticker, stock_rows in series.items():
        dates = [datetime.fromisoformat(row["date"]) for row in stock_rows]
        closes = [row["close"] for row in stock_rows]
        limit = stock_rows[0]["limit_pct"]
        ax.plot(dates, closes, label=f"{ticker} (limit +/-{limit:g}%)", linewidth=1.5)

    ax.set_title("Simulated Stock Prices with Daily Price Limits")
    ax.set_xlabel("Date")
    ax.set_ylabel("Close Price")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output, format="svg")
    plt.close(fig)

    return output


def main():
    parser = argparse.ArgumentParser(
        description="Generate a CSV dataset of three stocks with daily price limits."
    )
    parser.add_argument(
        "-o", "--output", default="stock_data.csv", help="output CSV file"
    )
    parser.add_argument(
        "-d", "--days", type=int, default=200, help="number of trading days"
    )
    parser.add_argument("--seed", type=int, default=None, help="random seed")
    parser.add_argument(
        "--start-date",
        type=date.fromisoformat,
        default=None,
        help="first date in YYYY-MM-DD format (default: today)",
    )
    parser.add_argument(
        "-p",
        "--plot",
        default="stock_chart.svg",
        help="output SVG chart file",
    )
    parser.add_argument(
        "--no-plot", action="store_true", help="skip generating the SVG chart"
    )
    args = parser.parse_args()

    rows = generate(args.output, args.days, args.seed, args.start_date)
    print(f"Wrote {len(rows)} rows to {args.output}")

    if not args.no_plot:
        plot(rows, args.plot)
        print(f"Wrote chart to {args.plot}")


if __name__ == "__main__":
    main()
