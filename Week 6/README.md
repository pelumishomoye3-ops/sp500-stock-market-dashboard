# S\&P 500 Stock Market Performance and Business Intelligence Dashboard

**Week 6, Track A: Data Analytics | AnalystLab Africa Experience Lab Internship
Author:** Oluwapelumi Shomoye

## 1\. Project purpose

This project analyses daily stock prices and trading volumes for 505 stocks from January 2014 to December 2017 (497,472 records). I wanted to understand how stocks performed, how risky they were and how actively they were traded, and to build an interactive dashboard that stakeholders can use to explore the data themselves.

All results describe the past. They are not current market data and do not predict future performance.

## 2\. Business questions I answered

1. Which stocks recorded the highest and lowest closing prices?
2. Which stocks recorded the highest and lowest percentage returns?
3. Which stocks experienced the greatest price volatility?
4. Which stocks recorded the highest trading volumes?
5. How did prices change between 2014 and 2017?
6. Which stocks experienced the largest daily price changes?

I also compared five stocks in detail: AAPL, MSFT, AMZN, JPM and XOM.

## 3\. Folder structure

```
Week 6 - Oluwapelumi Shomoye - Data Analytics
├── README.md
├── data
│   ├── raw          original CSV (never edited)
│   └── processed    sp500\_clean.csv (created by the script and notebook)
├── notebooks        Jupyter notebook with all analysis, interpretations and validation
├── scripts          data\_preparation.py
├── dashboard        app.py (Plotly Dash dashboard)
├── visualisations   saved charts
├── screenshots      dashboard screenshots (all four pages)
├── reports          data-quality assessment, KPI definition sheet, executive summary
└── validation       validation screenshots and evidence
```

## 4\. Tools and libraries

Python (Anaconda), Jupyter Notebook, pandas, NumPy, Matplotlib, Seaborn, Plotly and Dash.

## 5\. How to reproduce my work

1. Install Anaconda, then open **Anaconda Prompt** and install Dash (the other libraries come with Anaconda):
`pip install dash`
2. Put the original CSV in `data/raw`, named `S\&P 500 Stock Prices 2014-2017.csv`.
3. Create the cleaned dataset. In Anaconda Prompt, from the `scripts` folder, run:
`python data\_preparation.py`
Note: the cleaned file `sp500\_clean.csv` (about 73 MB) is too large for GitHub, so it is not included in the repository. This step creates it in `data/processed`.
4. Open the notebook. From the main folder run `jupyter notebook`, then open the notebook inside `notebooks`, and choose **Kernel > Restart Kernel and Run All Cells**.
5. Start the dashboard. From the `dashboard` folder run:
`python app.py`
Then open `http://127.0.0.1:8050` in a browser. Press Ctrl + C in the prompt to stop it.

## 6\. Methodology

* **Inspection:** I checked the structure, data types, symbols, date range, missing values, duplicates, zero-volume rows and incomplete histories.
* **Cleaning and preparation:** I converted the date column, sorted by symbol and date, and added year, month, quarter, daily price change, daily percentage return, daily trading range and 20-day and 50-day moving averages. Every calculation is done separately for each stock.
* **Analysis:** I answered six business questions and compared five stocks using percentage returns, because raw prices are not a fair way to compare stocks. For return and volatility questions I only used the 479 stocks with complete histories.
* **Dashboard:** I built a four-page Plotly Dash dashboard (Market Overview, Stock Price Performance, Returns and Volatility, Trading Volume Analysis) with stock and date filters.
* **Validation:** I rechecked key figures against independent calculations from the original data and tested the filters.

## 7\. Data-quality summary

* 497,472 records, 7 columns, 505 symbols, 1,007 dates (2 Jan 2014 to 29 Dec 2017).
* Missing values: 11 in open, 8 in high and 8 in low. I left them blank and did not replace them with zero.
* No duplicate symbol and date combinations.
* 4 zero-volume rows. I kept them for price calculations but treated their volume as missing (`volume\_clean`).
* 479 stocks have all 1,007 dates and 26 have shorter histories.
* 10 daily moves were larger than 40%. I flagged them (`extreme\_move\_flag`) and did not delete them, because they may come from stock splits or similar events.

## 8\. Key findings

* About 80% of the 479 full-history stocks ended higher than they started, and the median stock gained about 47%.
* Returns varied hugely: NVDA gained about 1,120% and CHK lost about 85%.
* Among my five stocks, AMZN had the highest return (+194%) and the highest volatility. XOM was the calmest and the only one that lost value (-16%).
* Heavy trading volume goes with bigger price moves, but not with a direction.
* Data limits (incomplete histories, possible split effects) mean long-term returns should be read with care.

The full findings, recommendations and limitations are in `reports/executive\_summary.docx` and in the notebook.

## 9\. Validation

I checked seven key figures against independent calculations: record and symbol counts, the average closing price, a daily return, a 20-day moving average, total returns, and a date-filtered result. All matched. I also tested the stock filter, the date filter and an empty selection. One difference appeared in the average volume of DHR, which is explained by excluding a zero-volume row on purpose. The evidence is in the `validation` folder.

## 10\. Assumptions and limitations

* The data covers 2014 to 2017 only, so findings are historical.
* There is no adjusted close column, so I cannot confirm that prices are adjusted for splits or dividends. This can affect long-term returns.
* There is no currency column. I assume prices are in US dollars.
* Not every stock has a full history, and I cannot confirm that every symbol was in the S\&P 500 for the whole period.
* Trading volume counts shares, not the money value of trades.
* Moving averages, returns and volatility describe the past and are not predictions.

## 11\. Deliverables

|Deliverable|Location|
|-|-|
|Jupyter notebook|`notebooks/`|
|Python data preparation script|`scripts/data\_preparation.py`|
|Interactive dashboard|`dashboard/app.py`|
|Analytical visualisations|`visualisations/`|
|KPI definition sheet|`reports/KPI\_definition\_sheet.xlsx`|
|Data-quality assessment|`reports/data\_quality\_assessment`|
|Dashboard screenshots|`screenshots/`|
|Validation evidence|`validation/`|
|Executive summary|`reports/executive\_summary.docx`|
|README|this file|



