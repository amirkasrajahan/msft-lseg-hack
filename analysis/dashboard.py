"""Step 7: an interactive dashboard. Move the exclusion line, see who is excluded and what it did to returns.

Run from the repo root:
    analysis/.venv/bin/pip install streamlit
    analysis/.venv/bin/streamlit run analysis/dashboard.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from rubric import BASE, company_score

ROOT = Path(__file__).resolve().parent.parent
PRICES = Path(__file__).resolve().parent / "data/prices.csv"

st.set_page_config(page_title="Ethos: what does the ethics screen cost?", layout="wide")


@st.cache_data
def load():
    records = {r["ticker"]: r for r in (json.loads(f.read_text()) for f in (ROOT / "data/ethics").glob("*.json")) if r["coverage"] == "full"}
    names = {u["ticker"]: u["name"] for u in json.loads((ROOT / "data/universe.json").read_text())}
    if PRICES.exists():
        prices = pd.read_csv(PRICES, index_col=0, parse_dates=True)
    else:  # first run on a fresh machine or host: download the same data as 04_fetch_prices.py
        import yfinance as yf
        tickers = [a["ticker"] for a in json.loads((ROOT / "data/market.json").read_text())["assets"]]
        fix = {"BT.A": "BT-A.L", "BTA": "BT-A.L", "RDSB": "SHEL.L", "RDSA": "SHEL.L"}
        sym = {t: fix.get(t, f"{t.replace('.', '-')}.L") for t in tickers}
        raw = yf.download(list(sym.values()), period="3y", auto_adjust=True, progress=False)["Close"]
        prices = raw.rename(columns={v: k for k, v in sym.items()}).dropna(axis=1, thresh=500).sort_index()
    return records, names, prices


def stats(r):
    growth = (1 + r).cumprod()
    return {
        "Yearly return": f"{growth.iloc[-1] ** (252 / len(r)) - 1:.1%}",
        "Volatility": f"{r.std() * np.sqrt(252):.1%}",
        "Worst fall": f"{(growth / growth.cummax() - 1).min():.1%}",
    }


records, names, prices = load()
causes = sorted({c for r in records.values() for c in r["causes"]})

st.title("Does an ethical screen cost returns?")
st.caption("96 FTSE 100 companies, 3 years of daily prices. Equal-weight groups. Past returns are not forecasts.")

with st.sidebar:
    st.header("Client settings")
    chosen = st.multiselect("Causes the client cares about", causes, default=causes)
    weight = st.slider("How strongly (1 mild, 5 strict)", 1, 5, 5)
    line = st.slider("Exclusion line (app default 8; lower is stricter)", 2.0, 14.0, 8.0, 0.5)
    half_life = st.slider("Years for an old incident to count half as much", 3, 30, 12)

p = {**BASE, "exclude": line, "half_life": half_life}
client = [{"causeId": c, "weight": weight} for c in chosen]
score = pd.Series({t: company_score(records[t], client, p) for t in prices.columns if t in records})
out = score[score >= line].sort_values(ascending=False)
kept = score.index.difference(out.index)

daily = prices.pct_change().dropna(how="all")
r_out, r_kept, r_all = (daily[list(g)].mean(axis=1) for g in (out.index, kept, score.index)) if len(out) else (None, None, None)

a, b, c = st.columns(3)
a.metric("Rated companies", len(score))
b.metric("Excluded", len(out))
c.metric("Kept", len(kept))

if len(out) == 0:
    st.info("Nobody is excluded with these settings. Lower the exclusion line or add causes.")
else:
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Growth of 100 invested")
        st.line_chart(pd.DataFrame({"Kept": (1 + r_kept).cumprod() * 100, "Excluded": (1 + r_out).cumprod() * 100, "All rated": (1 + r_all).cumprod() * 100}))
        st.dataframe(pd.DataFrame({"Kept": stats(r_kept), "Excluded": stats(r_out), "All rated": stats(r_all)}).T)
    with right:
        st.subheader("Excluded companies")
        st.dataframe(pd.DataFrame({"Company": [names.get(t, t) for t in out.index], "Score": out.round(1).values}, index=out.index), height=420)

st.caption("Look-ahead bias: ratings use incidents known today, applied to past prices. Severity comes from an AI research pass. See analysis/REPORT.md.")
