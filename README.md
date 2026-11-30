# Spend & Pray — comparison dashboard
Team 8 · IS 5960 · Standalone Streamlit research app

Navy, cream and gold styling to match the original Spend & Pray dashboard. No change to the data or KPI calculation logic.

## Launch on Windows
1. Extract the entire ZIP (do not run files inside the ZIP viewer).
2. Install Python 3.10 or 3.11 if needed.
3. Double-click `Run_Dashboard.bat`. The first run creates a virtual environment and installs requirements (internet required). Streamlit normally opens the dashboard in your browser.

Alternatively, open the extracted folder in VS Code and use the terminal:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (typically http://localhost:8501).

## What's included
- Six KPI cards and six interactive monthly trend + average-bar comparisons.
- Consistent navy 2025 / gold 2026 colors, zero-based shared axes, January 2026 divider, labels, change values, and takeaways.
- Feedback overlap breakdown and six monthly-average comparisons. The interface is intentionally chart-focused, with no tables or methodology expanders.
- Original 2025 and final revised 2026 datasets, plus approved Step 5 reference workbook. No uploads required. These are separate from live storefront data.

## Test
`python -m unittest -v test_metrics.py`
Tests reconcile all 24 months to Step 5 (within its rounding precision), check feedback deduplication and annual totals, and generate all six Plotly figures. Full Streamlit browser testing requires an installed Streamlit environment.

## Deployment
For Streamlit Community Cloud, push this folder's contents (including `data/`, `.streamlit/`, and `requirements.txt`) to a GitHub repository, then select `app.py` as the entry point. Keep the simulation separate from live customer order data. No credentials or APIs required.

## Methodology and limitations (kept outside the dashboard)
- Original data: `data/dataset_1_2025.xlsx` (1,200 orders). Improved simulation: `data/dataset_2_2026.xlsx` (1,224 orders).
- Monthly KPIs are recomputed from the order records, tracking records, campaign reference and activity map. Each year is averaged over its 12 calendar months; annual ratios use annual numerators and denominators.
- Revenue = sum of net revenue. Orders = distinct order IDs. Attributed = valid campaign/activity match with evidence; unattributed = its complement. Known source = verified match OR classifiable feedback, counted once per order.
- Monthly Budget-Based ROAS uses matched revenue divided by same-month activity cost as a planned-budget proxy, following the approved Step 5 calculation. Annual budget reconciles to unique campaign budgets. Missing/zero denominator returns N/A.
- 2025 ROAS and known-source coverage are unavailable. A relative change from a zero baseline is undefined, so no percentage growth is claimed.
- The modeled 25% campaign-match target, 40% feedback participation and 87.3% classifiable-response assumptions are scenario inputs, not observed results. Survey responses may be inaccurate and attribution does not prove incrementality. Historical costs are not an independently approved budget.
- `data/step5_reference.xlsx` is bundled for reconciliation; it is not used as the calculation input.

References: [Shopify attribution case](https://chukhaldin.ru/en/cases/shopify-attribution-tracking-core/), [Google Analytics UTM documentation](https://support.google.com/analytics/answer/10917952), [Zigpoll](https://www.zigpoll.com/). Verify external benchmark applicability before submission.
