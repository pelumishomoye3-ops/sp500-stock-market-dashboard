"""
Data preparation for the S&P 500 dashboard project (Week 6, Track A).

What this script does:
1. Loads the original CSV (the file in data/raw is never changed).
2. Converts the date column and sorts by symbol and date.
3. Adds year, month, quarter, daily price change, daily percentage return,
   daily trading range and 20-day and 50-day moving averages.
   Everything is calculated separately for each stock symbol.
4. Treats the 4 zero-volume rows as missing in volume_clean and flags
   daily moves larger than 40%.
5. Saves the result to data/processed/sp500_clean.csv.

Run it from the scripts folder:  python data_preparation.py
"""

import pandas as pd

RAW_FILE = "../data/raw/S&P 500 Stock Prices 2014-2017.csv"
OUT_FILE = "../data/processed/sp500_clean.csv"

# 1. Load and convert the date (the file uses month/day/year)
df = pd.read_csv(RAW_FILE)
df["date"] = pd.to_datetime(df["date"], format="%m/%d/%Y")

# 2. Sort so each stock is in date order
clean = df.sort_values(["symbol", "date"]).reset_index(drop=True)

# 3. Calendar fields
clean["year"] = clean["date"].dt.year
clean["month"] = clean["date"].dt.month
clean["quarter"] = clean["date"].dt.quarter

# 4. Price fields, calculated separately for each symbol
g = clean.groupby("symbol")["close"]
clean["price_change"] = g.diff()
clean["daily_return_pct"] = g.pct_change() * 100
clean["daily_range"] = clean["high"] - clean["low"]
clean["ma_20"] = g.transform(lambda s: s.rolling(20).mean())
clean["ma_50"] = g.transform(lambda s: s.rolling(50).mean())

# 5. Volume and extreme-move handling (missing prices are left blank, not zero)
clean["volume_clean"] = clean["volume"].where(clean["volume"] > 0)
clean["extreme_move_flag"] = clean["daily_return_pct"].abs() > 40

# 6. Save
clean.to_csv(OUT_FILE, index=False)

print("Rows:", len(clean), "| Columns:", clean.shape[1])
print("Symbols:", clean["symbol"].nunique())
print("Date range:", clean["date"].min().date(), "to", clean["date"].max().date())
print("Zero-volume rows set to missing:", clean["volume_clean"].isnull().sum())
print("Extreme moves flagged:", int(clean["extreme_move_flag"].sum()))
print("Saved to", OUT_FILE)