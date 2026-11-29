#!/usr/bin/env python3
"""Generate a CSV dataset of three simulated stocks with daily price limits."""

import argparse
import csv
import random
from datetime import date, timedelta

STOCKS = [
    {"ticker": "LOW1", "name": "Low Volatility", "limit": 0.01, "price": 100.0},
    {"ticker": "MID3", "name": "Medium Volatility", "limit": 0.03, "price": 50.0},
    {"ticker": "HIGH7", "name": "High Volatility", "limit": 0.07, "price": 25.0},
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
    args = parser.parse_args()

    rows = generate(args.output, args.days, args.seed, args.start_date)
    print(f"Wrote {len(rows)} rows to {args.output}")


if __name__ == "__main__":
    main()
