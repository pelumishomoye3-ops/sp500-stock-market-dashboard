# S&P 500 Stock Market Dashboard (2014-2017)
# Run from the dashboard folder with:  python app.py

import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output, dash_table

# ---------- 1. Load the cleaned data ----------
df = pd.read_csv("../data/processed/sp500_clean.csv", parse_dates=["date"])
ALL_SYMBOLS = sorted(df["symbol"].unique())
DEFAULT_SYMBOLS = ["AAPL", "MSFT", "AMZN", "JPM", "XOM"]
MIN_DATE = df["date"].min().date()
MAX_DATE = df["date"].max().date()

app = Dash(__name__, suppress_callback_exceptions=True)
app.title = "S&P 500 Dashboard"


# ---------- 2. Small helpers ----------
def kpi(title, value):
    return html.Div(
        style={"border": "1px solid #ccc", "borderRadius": "8px",
               "padding": "10px 20px", "minWidth": "180px", "textAlign": "center"},
        children=[html.Div(title, style={"fontSize": "13px", "color": "#555"}),
                  html.H3(value, style={"margin": "5px 0"})])


def graph(fig):
    return dcc.Graph(figure=fig)


def table(data):
    return dash_table.DataTable(
        data=data.to_dict("records"),
        columns=[{"name": c, "id": c} for c in data.columns],
        style_cell={"textAlign": "left", "padding": "6px"},
        style_header={"fontWeight": "bold"})


def summary_stats(sel):
    out = sel.groupby("symbol").agg(
        first_close=("close", "first"), last_close=("close", "last"),
        highest_close=("close", "max"), lowest_close=("close", "min"),
        avg_daily_return_pct=("daily_return_pct", "mean"),
        volatility_pct=("daily_return_pct", "std"),
        avg_volume=("volume_clean", "mean"))
    out["total_return_pct"] = (out["last_close"] / out["first_close"] - 1) * 100
    return out.round(2).reset_index()


# ---------- 3. The four pages ----------
def page_overview(d, sel):
    counts = d.groupby("symbol").size().reset_index(name="trading_days")
    by_year = d.groupby("year")["close"].mean().reset_index(name="avg_close")
    start, end = d["date"].min().date(), d["date"].max().date()
    return html.Div([
        html.Div(style={"display": "flex", "gap": "15px", "flexWrap": "wrap", "margin": "15px 0"},
                 children=[kpi("Total stock symbols", f"{d['symbol'].nunique():,}"),
                           kpi("Total trading records", f"{len(d):,}"),
                           kpi("Date range", f"{start} to {end}"),
                           kpi("Avg closing price (selected stocks)", f"${sel['close'].mean():,.2f}")]),
        graph(px.histogram(counts, x="trading_days", nbins=30,
                           title="Stock symbol distribution: how many trading days each stock has",
                           labels={"trading_days": "Number of trading days"})),
        graph(px.bar(by_year, x="year", y="avg_close",
                     title="Market overview: average closing price of all stocks by year",
                     labels={"avg_close": "Average close ($)"})),
    ])


def page_price(sel, symbols):
    focus = symbols[0]
    f = sel[sel["symbol"] == focus]
    return html.Div([
        html.P(f"Charts 2 to 4 show the first selected stock: {focus}"),
        graph(px.line(sel, x="date", y="close", color="symbol", title="Closing price trends")),
        graph(px.line(f, x="date", y=["open", "high", "low", "close"],
                      title=f"{focus}: open, high, low and close")),
        graph(px.bar(f, x="date", y="price_change", title=f"{focus}: daily price change ($)")),
        graph(px.line(f, x="date", y=["close", "ma_20", "ma_50"],
                      title=f"{focus}: close with 20-day and 50-day moving averages")),
    ])


def page_returns(sel):
    stats = summary_stats(sel)
    return html.Div([
        graph(px.line(sel, x="date", y="daily_return_pct", color="symbol",
                      title="Daily percentage returns")),
        graph(px.bar(stats, x="symbol", y="avg_daily_return_pct", title="Average daily return (%)")),
        graph(px.histogram(sel, x="daily_return_pct", color="symbol", nbins=100,
                           barmode="overlay", opacity=0.6, range_x=[-8, 8],
                           title="Return distribution (daily % return)")),
        graph(px.bar(stats, x="symbol", y="volatility_pct",
                     title="Historical volatility (standard deviation of daily returns, %)")),
        html.H4("Comparison of selected stocks"),
        table(stats[["symbol", "total_return_pct", "avg_daily_return_pct",
                     "volatility_pct", "highest_close", "lowest_close"]]),
    ])


def page_volume(sel):
    v = sel.dropna(subset=["volume_clean"]).copy()
    v["volume_20d_avg"] = v.groupby("symbol")["volume_clean"].transform(lambda s: s.rolling(20).mean())
    avg_vol = v.groupby("symbol")["volume_clean"].mean().reset_index(name="avg_volume")
    hi = v.loc[v.groupby("symbol")["volume_clean"].idxmax(), ["symbol", "date", "volume_clean"]].assign(type="Highest")
    lo = v.loc[v.groupby("symbol")["volume_clean"].idxmin(), ["symbol", "date", "volume_clean"]].assign(type="Lowest")
    extremes = pd.concat([hi, lo])
    extremes["date"] = extremes["date"].dt.date
    extremes["volume_clean"] = extremes["volume_clean"].astype("int64")
    extremes = extremes.rename(columns={"volume_clean": "volume"}).sort_values(["symbol", "type"])
    v["abs_return_pct"] = v["daily_return_pct"].abs()
    corr = pd.DataFrame({
        "symbol": sorted(v["symbol"].unique()),
        "correlation (volume vs size of daily move)": [
            round(v.loc[v["symbol"] == s, "volume_clean"].corr(v.loc[v["symbol"] == s, "abs_return_pct"]), 3)
            for s in sorted(v["symbol"].unique())]})
    return html.Div([
        graph(px.line(v, x="date", y="volume_20d_avg", color="symbol",
                      title="Trading volume trend (20-day average)")),
        graph(px.bar(avg_vol, x="symbol", y="avg_volume", title="Average daily trading volume")),
        html.H4("Highest and lowest volume observations"),
        table(extremes),
        graph(px.scatter(v, x="volume_clean", y="abs_return_pct", color="symbol", opacity=0.4,
                         log_x=True, title="Trading volume vs size of daily price move",
                         labels={"volume_clean": "Volume (log scale)", "abs_return_pct": "Absolute daily return (%)"})),
        html.H4("Correlation between volume and the size of the daily move"),
        table(corr),
    ])


# ---------- 4. Layout (filters + tabs) ----------
app.layout = html.Div(style={"fontFamily": "Arial", "margin": "20px"}, children=[
    html.H2("S&P 500 Stock Market Dashboard (2014-2017)"),
    html.P("Historical data only. Past performance does not guarantee future returns."),
    html.Div(style={"display": "flex", "gap": "30px", "flexWrap": "wrap"}, children=[
        html.Div(style={"minWidth": "380px", "flex": "1"}, children=[
            html.Label("Select stocks"),
            dcc.Dropdown(id="symbols", multi=True, value=DEFAULT_SYMBOLS,
                         options=[{"label": s, "value": s} for s in ALL_SYMBOLS])]),
        html.Div(children=[
            html.Label("Date range"), html.Br(),
            dcc.DatePickerRange(id="dates", min_date_allowed=MIN_DATE, max_date_allowed=MAX_DATE,
                                start_date=MIN_DATE, end_date=MAX_DATE, display_format="YYYY-MM-DD")]),
    ]),
    dcc.Tabs(id="tabs", value="overview", children=[
        dcc.Tab(label="1. Market Overview", value="overview"),
        dcc.Tab(label="2. Stock Price Performance", value="price"),
        dcc.Tab(label="3. Returns and Volatility", value="returns"),
        dcc.Tab(label="4. Trading Volume Analysis", value="volume"),
    ]),
    html.Div(id="content"),
])


# ---------- 5. One callback that rebuilds the page when a filter changes ----------
@app.callback(Output("content", "children"),
              Input("tabs", "value"), Input("symbols", "value"),
              Input("dates", "start_date"), Input("dates", "end_date"))
def render(tab, symbols, start, end):
    if not symbols:
        return html.P("Please select at least one stock.")
    d = df[(df["date"] >= pd.to_datetime(start)) & (df["date"] <= pd.to_datetime(end))]
    sel = d[d["symbol"].isin(symbols)]
    if sel.empty:
        return html.P("No data for this selection. Try a different date range or stock.")
    if tab == "overview":
        return page_overview(d, sel)
    if tab == "price":
        return page_price(sel, symbols)
    if tab == "returns":
        return page_returns(sel)
    return page_volume(sel)


if __name__ == "__main__":
    app.run(debug=False)