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

## Animated timeline

`stock_animation.py` reads `stock_data.csv` and renders an animated SVG where
each stock's price line is drawn over time, a marker travels along every series,
and a playhead sweeps the shared date axis.

```bash
python stock_animation.py
```

This writes `stock_animation.svg`. Use `--input`, `--output`, or `--duration` to
customise the source, destination, and loop length (seconds).

## Interactive Plotly charts

See [PLOTLY.md](PLOTLY.md) for a guide to using the Plotly library in Python.
`stock_plotly.py` turns `stock_data.csv` into an interactive HTML chart:

```bash
python stock_plotly.py
python stock_plotly.py --kind candlestick --ticker HIGH7 -o high7.html
```

This writes `stock_plotly.html`, which you can open in any browser.
