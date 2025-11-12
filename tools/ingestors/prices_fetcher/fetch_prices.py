import csv
import os
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

DATA_ROOT = os.environ.get(
    "BALANCE_DATA_DIR",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "data-initial")),
)
PRICES_DIR = os.path.join(DATA_ROOT, "prices")
os.makedirs(PRICES_DIR, exist_ok=True)

TICKER_SOURCE = "https://finfo-api.vndirect.com.vn/v4/stocks"
HISTORY_SOURCE = "https://iboard.ssi.com.vn/dchart/api/history"

SESSION = requests.Session()
RETRY = Retry(
    total=5,
    backoff_factor=0.4,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
)
ADAPTER = HTTPAdapter(max_retries=RETRY)
SESSION.mount("http://", ADAPTER)
SESSION.mount("https://", ADAPTER)
SESSION.headers.update(
    {
        "User-Agent": "BalanceBot/1.0 (+https://balance.vn) respect-robots",
        "Accept": "application/json",
    }
)


def fetch_hose_tickers(limit: int = 200) -> List[str]:
    params = {
        "q": "type:stock~exchange:HOSE",
        "fields": "ticker",
        "size": limit,
        "sort": "ticker",
        "page": 1,
    }
    try:
        resp = SESSION.get(TICKER_SOURCE, params=params, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
        data = payload.get("data") or []
        tickers = [item.get("ticker") for item in data if item.get("ticker")]
        return tickers[:limit]
    except Exception:
        # Fallback to curated list (top VN30 etc.)
        fallback = [
            "VIC", "VHM", "VNM", "VCB", "TCB", "HPG", "NVL", "MSN", "VIB", "VPB",
            "SSI", "STB", "MWG", "BVH", "FPT", "GAS", "VCI", "VRE", "PDR", "CTG",
            "PLX", "SAB", "KDH", "HDB", "MBB", "BID", "POW", "PNJ", "REE", "VJC",
            "ACB", "DIG", "GVR", "HSG", "DXG", "NLG", "EIB", "VND", "LPB", "BVH",
            "HAG", "DRC", "DGC", "DPM", "DPR", "GEX", "GEG", "HBC", "HDG", "HNG",
            "HCM", "IMP", "KDC", "KOS", "MSH", "ORS", "PVD", "RAL", "SBT", "SCR",
            "SHS", "SZC", "TCH", "TPB", "VDS", "VNE", "VPG", "VPI", "VSH", "VTP",
            "VTO", "YEG", "ANV", "AST", "BFC", "BHN", "BMP", "CII", "CLC", "CMG",
            "CMX", "CRE", "CSV", "CTD", "CTS", "DHA", "DHG", "DHC", "DHM", "DRI",
            "DXS", "ELC", "EVG", "FCN", "FIT", "FLC", "FRT", "FUCVREIT", "GAB",
            "GIL", "HAX", "HHV", "HII", "HQC", "HU1", "HUT", "HVH", "ICT", "IDI",
            "ITC", "ITA", "KBC", "KDH", "KSB", "LDG", "LGL", "LHG", "LIX", "LM8",
            "LSS", "MCP", "MDG", "MSB", "NAF", "NAV", "NNC", "NRC", "NT2", "NTL",
            "OCB", "OGC", "ORS", "PDR", "PET", "PGD", "PHC", "PHR", "PIT", "PJT",
            "PPC", "PSH", "PTB", "PTC", "PTL", "PVT", "QCG", "RAL", "RDP", "S4A",
            "SAM", "SAV", "SBA", "SBV", "SC5", "SCR", "SCS", "SFC", "SGN", "SGT",
            "SGV", "SHA", "SHI", "SJD", "SLS", "SPM", "SRC", "SSB", "SSG", "SSM",
            "ST8", "STG", "SZC", "SZL", "TDC", "TDH", "TDM", "TIG", "TIP", "TIX",
            "TLG", "TMP", "TMS", "TNA", "TNC", "TNG", "TPB", "TRA", "TRC", "TV2",
            "TVB", "TVS", "VAF", "VCA", "VCF", "VCG", "VCI", "VDP", "VDS", "VEA",
            "VGC", "VGT", "VHC", "VHM", "VIB", "VIS", "VIX", "VKC", "VNB", "VNG",
            "VNL", "VNM", "VOS", "VPB", "VPH", "VPI", "VPR", "VRC", "VRE", "VSH",
            "VSI", "VTB", "VTO", "YBM",
        ]
        return fallback[:limit]


def fetch_history(symbol: str, days: int = 35, resolution: str = "5") -> Dict[str, Any]:
    now = datetime.utcnow()
    start = now - timedelta(days=days)
    params = {
        "symbol": symbol,
        "resolution": resolution,
        "from": int(start.timestamp()),
        "to": int(now.timestamp()),
    }
    resp = SESSION.get(HISTORY_SOURCE, params=params, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    return data


def write_csv(symbol: str, data: Dict[str, Any]):
    status = data.get("s")
    if status != "ok":
        return 0
    timestamps = data.get("t", [])
    opens = data.get("o", [])
    highs = data.get("h", [])
    lows = data.get("l", [])
    closes = data.get("c", [])
    volumes = data.get("v", [])

    path = os.path.join(PRICES_DIR, f"{symbol}.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ts", "open", "high", "low", "close", "volume"])
        for idx, ts in enumerate(timestamps):
            writer.writerow(
                [
                    datetime.utcfromtimestamp(ts).isoformat(),
                    opens[idx],
                    highs[idx],
                    lows[idx],
                    closes[idx],
                    volumes[idx],
                ]
            )
    return len(timestamps)


def write_vnindex(data: Dict[str, Any]):
    status = data.get("s")
    if status != "ok":
        return 0
    path = os.path.join(PRICES_DIR, "VNINDEX.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ts", "value"])
        for ts, value in zip(data.get("t", []), data.get("c", [])):
            writer.writerow([datetime.utcfromtimestamp(ts).isoformat(), value])
    return len(data.get("t", []))


def main():
    tickers = fetch_hose_tickers(limit=200)
    print(f"[Prices] Fetching history for {len(tickers)} tickers...")
    total_points = 0
    for idx, ticker in enumerate(tickers, start=1):
        try:
            history = fetch_history(ticker, days=35, resolution="1")
            count = write_csv(ticker, history)
            total_points += count
            if idx % 10 == 0:
                print(f"  -> {idx}/{len(tickers)} tickers processed")
            time.sleep(0.2)
        except Exception as exc:
            print(f"[WARN] Failed to fetch {ticker}: {exc}")
            continue

    try:
        vnindex = fetch_history("VNINDEX", days=35, resolution="1")
        vn_points = write_vnindex(vnindex)
        total_points += vn_points
    except Exception as exc:
        print(f"[WARN] Failed to fetch VNINDEX: {exc}")

    print(f"[Prices] Completed. Data points: {total_points}")


if __name__ == "__main__":
    main()



