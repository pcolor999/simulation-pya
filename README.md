# simulation-pya

Generate a CSV dataset of three simulated stocks over 200 days, each with a
different daily limit up / limit down (1%, 3%, and 7%), all starting at the
same price, plus an SVG chart.

## Usage

```bash
pip install -r requirements.txt
python stock_simulation.py --seed 42 --start-date 2026-01-01
```

This writes `stock_data.csv` and `stock_chart.svg`. Use `--no-plot` to skip the
chart, or `--plot path.svg` to choose a different chart path.
