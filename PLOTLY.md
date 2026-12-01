# Using Plotly in Python

[Plotly](https://plotly.com/python/) is an open-source graphing library that
produces interactive, browser-based charts. Unlike a static image, a Plotly
figure supports hover tooltips, zooming, panning, and legends you can toggle —
all without writing JavaScript. This guide covers the essentials and finishes
with the example in [`stock_plotly.py`](stock_plotly.py).

## Installation

```bash
pip install plotly
```

[Plotly Express](https://plotly.com/python/plotly-express/), the high-level API,
also needs `pandas`:

```bash
pip install plotly pandas
```

Static image export (PNG, SVG, PDF) additionally requires
[Kaleido](https://github.com/plotly/Kaleido):

```bash
pip install kaleido
```

## Quick start with Plotly Express

Plotly Express is the fastest way to make a chart from a DataFrame. Most
functions take your data plus column names:

```python
import plotly.express as px

df = px.data.gapminder()
fig = px.line(
    df,
    x="year",
    y="lifeExp",
    color="continent",
    title="Life expectancy by continent",
    labels={"lifeExp": "Life expectancy", "year": "Year"},
)
fig.show()
```

`fig.show()` opens the chart in your browser (or renders it inline in a
notebook). Plotly Express also provides `scatter`, `bar`, `histogram`, `box`,
`pie`, and many other chart types.

## Anatomy of a figure

Every figure is a JSON-like object with three keys:

| Key      | Purpose                                              |
| -------- | ---------------------------------------------------- |
| `data`   | A list of traces — one entry per plotted series      |
| `layout` | Titles, axes, legend, margins, templates, etc.       |
| `frames` | Optional animation frames                            |

You can inspect and even round-trip a figure as JSON:

```python
fig = px.bar(x=["a", "b", "c"], y=[3, 7, 2])
print(fig.to_dict())           # Python dictionary
print(fig.to_json())           # JSON string
fig.write_html("chart.html")   # self-contained HTML file
```

## Building charts with graph_objects

For full control, use `plotly.graph_objects` (often aliased as `go`). You create
a `Figure`, add traces, then update the layout:

```python
import plotly.graph_objects as go

fig = go.Figure()
fig.add_trace(
    go.Scatter(
        x=["2026-01-01", "2026-01-02", "2026-01-03"],
        y=[100.0, 101.5, 99.8],
        mode="lines+markers",
        name="LOW1",
    )
)
fig.update_layout(
    title="Closing price",
    xaxis_title="Date",
    yaxis_title="Price",
    template="plotly_white",
    hovermode="x unified",
)
fig.show()
```

Add more traces by calling `add_trace` again — each becomes a legend entry you
can toggle.

## Multiple traces and subplots

`make_subplots` arranges several figures in a grid and can share axes:

```python
from plotly.subplots import make_subplots
import plotly.graph_objects as go

fig = make_subplots(
    rows=2,
    cols=1,
    shared_xaxes=True,
    subplot_titles=("Price", "Daily change %"),
)

fig.add_trace(
    go.Scatter(x=dates, y=closes, mode="lines", name="Close"),
    row=1,
    col=1,
)
fig.add_trace(
    go.Bar(x=dates, y=changes, name="Change %"),
    row=2,
    col=1,
)
fig.update_layout(height=600, template="plotly_white")
fig.show()
```

## Saving and sharing

```python
fig.write_html("chart.html")                          # standalone HTML
fig.write_html("chart.html", include_plotlyjs="cdn")  # smaller file, needs internet
fig.write_image("chart.png", width=1200, height=600)  # needs kaleido
```

`write_html` is the most reliable option because the file works offline and keeps
all interactivity. Use `include_plotlyjs="cdn"` when you want a smaller file and
the viewer has internet access.

## Animated charts

Animations use `frames` plus optional play/pause buttons. Each frame carries the
traces at that point in time:

```python
import plotly.graph_objects as go

dates = ["2026-01-01", "2026-01-02", "2026-01-03"]
values = [100.0, 101.5, 99.8]

frames = [
    go.Frame(
        data=[go.Scatter(x=dates[: i + 1], y=values[: i + 1], mode="lines+markers")],
        name=dates[i],
    )
    for i in range(len(dates))
]

fig = go.Figure(
    data=[go.Scatter(x=dates[:1], y=values[:1], mode="lines+markers")],
    frames=frames,
)
fig.update_layout(
    title="Price over time",
    updatemenus=[
        {
            "type": "buttons",
            "buttons": [
                {
                    "label": "Play",
                    "method": "animate",
                    "args": [None, {"frame": {"duration": 400}, "fromcurrent": True}],
                },
                {
                    "label": "Pause",
                    "method": "animate",
                    "args": [[None], {"frame": {"duration": 0}, "mode": "immediate"}],
                },
            ],
        }
    ],
)
fig.show()
```

## Using Plotly with this repository

`stock_plotly.py` reads the CSV produced by `stock_simulation.py` and renders an
interactive chart, demonstrating `graph_objects`, multiple traces, and
candlesticks with the real dataset:

```bash
pip install -r requirements.txt

# Interactive line chart of all three stocks (default)
python stock_plotly.py

# Candlestick chart for one ticker
python stock_plotly.py --kind candlestick --ticker HIGH7 -o high7.html
```

The script writes `stock_plotly.html`, which you can open in any browser.

## Tips

- **Use `plotly_white` or `plotly_dark`** as a `template` for consistent styling.
- **`hovermode="x unified"`** shows all series in one tooltip, which is ideal for
  time series.
- **Plotly Express first, `graph_objects` when you need control.** You can always
  start with `px` and refine with `fig.update_*`.
- **Prefer `write_html` for sharing.** Static image export needs the extra
  `kaleido` dependency.
- **Dates as strings are fine** — Plotly parses ISO dates automatically.
