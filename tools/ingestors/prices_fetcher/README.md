# Prices Fetcher

`fetch_prices.py` downloads historical intraday quotes for 200 HOSE tickers (default) plus VN-Index.

- Sources:
  - HOSE ticker list from `https://finfo-api.vndirect.com.vn/v4/stocks`
  - OHLCV data from `https://iboard.ssi.com.vn/dchart/api/history`
- Default coverage: 35 days, 1-minute resolution (≈1.5M datapoints)
- Output directory: `data-initial/prices/`
  - Ticker CSV: `ts,open,high,low,close,volume`
  - `VNINDEX.csv`: `ts,value`

Usage (after Docker containers are up so shared volume is mounted):

```bash
python tools/ingestors/prices_fetcher/fetch_prices.py
```

Environment:

- `BALANCE_DATA_DIR` (optional) to override output root.



