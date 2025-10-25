import time
import json
import requests
import pandas as pd

API_URL = "https://www.nseindia.com/api/allIndices"
PAGE_URL = "https://www.nseindia.com/market-data/live-market-indices"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": PAGE_URL,
    "Origin": "https://www.nseindia.com",
}

s = requests.Session()   
s.get(PAGE_URL, headers=HEADERS, timeout=10)
time.sleep(0.5)

resp = s.get(API_URL, headers=HEADERS, timeout=20)
resp.raise_for_status()

data = resp.json()
pretty_data = json.dumps(data, indent=4)
with open("all_indices_data.json", "w", encoding="utf-8") as fh:
    fh.write(pretty_data)

df = pd.DataFrame(data['data'])
#print(df.head(10))

df["high"] = pd.to_numeric(df["high"], errors="coerce")
df["low"] = pd.to_numeric(df["low"], errors="coerce")   
df["previousClose"] = pd.to_numeric(df["previousClose"], errors="coerce")

# vectorized True Range (elementwise max of three measures)
tr1 = df["high"] - df["low"]
tr2 = (df["high"] - df["previousClose"]).abs()
tr3 = (df["previousClose"] - df["low"]).abs()
df["ATR"] = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
df["FV"] = df["ATR"] / df["previousClose"] * 16/1.4

# write CSV using utf-8-sig for better Excel compatibility on Windows
df.to_csv("all_indices_data.csv", index=False, encoding="utf-8-sig")

# select FV for both NIFTY 50 and NIFTY BANK
req_index = df.loc[df["index"].isin(["NIFTY 50", "NIFTY BANK", "NIFTY MIDCAP SELECT"]), ["index", "FV"]]
print(req_index)