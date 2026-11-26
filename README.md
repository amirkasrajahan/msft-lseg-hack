# Ethos: an AI adviser for ethical investing

**Invest with purpose. Grow with confidence.**

Ethos helps charities and ethical institutions, such as law firms, decide where to invest. It interviews the client, screens
UK-listed companies against their rules, rates the rest on cited evidence of real incidents, and builds a portfolio with a
reason for every holding and for every company left out.

Built by a team of three for the **Microsoft x LSEG London Hackathon 2026**. This is my copy of the team repository
([rayhanmanoly/msft-lseg-hack](https://github.com/rayhanmanoly/msft-lseg-hack)), shared with the team's agreement, where I continue
the data analysis side of the project.

## How it works

1. **Intake.** A chat with Ethos turns the client's own words into a structured profile: risk level, excluded sectors and
   activities, and the causes they care about, each with a strength.
2. **Screen.** Rules on sector and activity remove companies (332 down to about 107 for a typical client).
3. **Ethics check.** Each remaining company is rated from dated, cited incidents using a scoring rubric. Companies without
   enough evidence are marked "not rated", never treated as clean.
4. **Allocation.** A portfolio optimiser picks weights inside a risk budget set by the client's investment horizon.
5. **Report.** A calm one-page report with the summary first and every detail one click away.

## Who did what

| Person | Work |
|---|---|
| **Amir (me)** | Frontend and report design in Next.js and React. The chat intake flow and editable steps. The ethics-scoring rubric, tuned against the real evidence data. The landing and About pages. The data analysis in [`analysis/`](analysis/). |
| **Rayhan Manoly** | Pipeline and orchestration, the API routes, the evidence cache (110 researched companies with cited sources), and the shared data contracts. |
| **Kenza Driss** | Financial side: market data from daily prices, expected returns and risk, and the portfolio optimisation with three horizon options. |

## Case study: does an ethical screen cost returns?

**Question.** Ethos excludes companies using a scoring rule on cited incidents. How much do the rule's settings decide who is excluded, and did excluding those companies cost money over three years?

**Data.** 110 researched companies with 308 dated incidents (collected by a teammate with an AI research pass), plus 760 days of prices for 97 FTSE 100 companies that I downloaded myself.

**Method.** I rebuilt the scoring rule in Python and checked it against the app's TypeScript (identical results), moved one setting at a time, then rated the priced companies for a strict client, held each group in equal parts and compared returns, risk and worst fall. A random-baseline test (1,000 random groups of the same size) shows whether the gap is more than luck. The same questions are also answered in SQL.

**Findings.**
- The exclusion line decides the outcome: 12 companies excluded at the app's line, 18 if stricter, 6 if looser. How fast old incidents fade matters too (10 to 13 companies change), the weight on unproven allegations barely does.
- In this window the excluded group returned more (19.6% vs 13.9% a year) at the same risk, but 92% of random groups of that size did worse, so the gap is high, not extreme.
- Diversification gains flatten after about 10 to 15 holdings (26% volatility for 1 company, 14% for 10, 12% for 40).
- **Recommendation:** the screen did not add measurable risk and its return effect cannot be told apart from luck, so a charity can adopt it on ethical grounds rather than for returns.

**Limitations.** Ratings use incidents known today applied to past prices (look-ahead bias). Three years is short. Severity and scale come from an AI pass, and only 107 of 332 companies have full evidence. Equal weights, not the app's optimised portfolios. Not financial advice.

**Data preparation.** 97 tickers mapped to Yahoo symbols and all 97 downloaded (760 days); 20 missing price cells across 14 series left as gaps rather than filled; prices joined to evidence records, 96 matched and 1 priced company with no full evidence left out; 107 of 110 evidence records had full coverage.

**See it.** One-page report: [`analysis/REPORT.md`](analysis/REPORT.md). Step-by-step write-up: [`analysis/README.md`](analysis/README.md). **Live dashboard:** [https://ethos-ethics-screen.streamlit.app/](https://ethos-ethics-screen.streamlit.app/) (move the exclusion line and see who is excluded and what it did to returns; it may take about 30 seconds to wake up). To run it locally: `analysis/.venv/bin/streamlit run analysis/dashboard.py`.

| Step | Script |
|---|---|
| 1. Incident counts by cause and sector | [`01_incidents.py`](analysis/01_incidents.py) |
| 2. Rubric sensitivity | [`02_rubric_sensitivity.py`](analysis/02_rubric_sensitivity.py) |
| 3. Market risk and diversification | [`03_market_risk.py`](analysis/03_market_risk.py) |
| 4. Own price data pull | [`04_fetch_prices.py`](analysis/04_fetch_prices.py) |
| 5. Ethics backtest with random baseline | [`05_ethics_backtest.py`](analysis/05_ethics_backtest.py) |
| 6. SQL version | [`06_sql.py`](analysis/06_sql.py) |
| 7. Streamlit dashboard | [`dashboard.py`](analysis/dashboard.py) |

![Incidents by cause](analysis/charts/incidents_by_cause.png)
![Backtest growth](analysis/charts/ethics_backtest_growth.png)

## Run it

```bash
npm install
cp .env.example .env     # add AZURE_OPENAI_API_KEY for the chat
npm run dev              # http://localhost:3000
```

For the analysis:

```bash
python3 -m venv analysis/.venv && analysis/.venv/bin/pip install pandas matplotlib
analysis/.venv/bin/python analysis/01_incidents.py
```

Team documentation: [docs/TEAM_REFERENCE.md](docs/TEAM_REFERENCE.md), current status in [CONTEXT.md](CONTEXT.md).
