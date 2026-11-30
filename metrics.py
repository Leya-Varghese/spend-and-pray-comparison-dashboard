"""Compute the six approved KPIs directly from the final research workbooks."""
from pathlib import Path
from numbers import Real
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
YEARS = (2025, 2026)
VALID_SOURCES = {"Instagram", "Facebook", "Influencer", "Farmers Market", "Word of Mouth", "Direct Search", "Other Website"}
KPIS = [
    ("Sales Revenue", "Total Sales Revenue", "USD", "Higher", "Net revenue after discounts"),
    ("Total Orders", "Total Orders", "orders", "Higher", "Distinct completed purchases"),
    ("Attributed %", "Attributed Orders", "%", "Higher", "Orders with verified campaign evidence"),
    ("Unattributed %", "Unattributed Orders", "%", "Lower", "Orders without a verified campaign match"),
    ("Monthly ROAS", "Budget-Based ROAS", "x", "Higher", "Verified matched revenue per dollar of modeled budget"),
    ("Known Source %", "Known-Source Coverage", "%", "Higher", "Orders with a verified match or classifiable feedback"),
]

def normalize_dates(s):
    # The final workbook mixes Excel serials and date objects. Preserve both.
    return pd.to_datetime(s.map(lambda v: pd.to_datetime(v, unit="D", origin="1899-12-30") if isinstance(v, Real) and not pd.isna(v) else pd.to_datetime(v)), errors="raise")

def read(path, sheet):
    return pd.read_excel(path, sheet_name=sheet, engine="openpyxl")

def ratio(n, d, factor=1):
    return n.div(d.replace(0, np.nan)) * factor

def load_metrics(data=DATA):
    data = Path(data)
    frames = []
    feedback_counts = None
    for year in YEARS:
        path = data / f"dataset_{year-2024}_{year}.xlsx"
        orders = read(path, "FACT_ORDER")
        if not orders.Order_ID.is_unique or orders.Order_ID.isna().any():
            raise ValueError(f"{year}: duplicate or missing order ID")
        dates = normalize_dates(orders.Order_Date)
        if not dates.dt.year.eq(year).all():
            raise ValueError(f"{year}: unexpected order date")
        orders["Month"] = dates.dt.month
        orders["matched"] = False
        orders["feedback"] = False
        if year == 2026:
            tracking = read(path, "FACT_ORDER_TRACKING")
            campaigns = read(path, "CAMPAIGN_BUDGET_REFERENCE")
            mapping = read(path, "ACTIVITY_CAMPAIGN_MAP")
            activities = read(path, "FACT_MARKETING_ACTIVITY")
            if not campaigns.Campaign_ID.is_unique or not mapping.Activity_ID.is_unique:
                raise ValueError("Campaign and activity keys must be unique")
            if set(mapping.Activity_ID) != set(activities.Activity_ID):
                raise ValueError("Activity mapping is incomplete")
            if set(orders.Order_ID) != set(tracking.Order_ID):
                raise ValueError("Order tracking records do not cover the order population")
            orders = orders.merge(tracking, on="Order_ID", validate="one_to_one")
            activity_campaign = orders.Matched_Activity_ID.map(mapping.set_index("Activity_ID").Campaign_ID)
            signal = orders[["UTM_Campaign", "Promo_Code", "QR_Code_ID"]].notna().any(axis=1)
            orders["matched"] = (orders.Match_Status.eq("Matched") & orders.Campaign_ID.isin(campaigns.Campaign_ID) & activity_campaign.eq(orders.Campaign_ID) & signal)
            if not orders.matched.eq(orders.Match_Status.eq("Matched")).all():
                raise ValueError("A matched order lacks valid campaign/activity evidence")
            responded = orders.Feedback_Response_Status.eq("Responded")
            orders["feedback"] = responded & orders.Survey_Reported_Source.isin(VALID_SOURCES)
            m, f = orders.matched, orders.feedback
            feedback_counts = {"total": len(orders), "campaign_only": int((m & ~f).sum()), "both": int((m & f).sum()), "feedback_only": int((~m & f).sum()), "unknown": int((~m & ~f).sum()), "responded": int(responded.sum()), "classifiable": int(f.sum())}
        orders["known"] = orders.matched | orders.feedback
        orders["matched_revenue"] = orders.Net_Revenue.where(orders.matched, 0)
        monthly = orders.groupby("Month").agg(**{"Total Orders": ("Order_ID", "nunique"), "Sales Revenue": ("Net_Revenue", "sum"), "Matched Orders": ("matched", "sum"), "Known Source Orders": ("known", "sum"), "Matched Revenue": ("matched_revenue", "sum")}).reindex(range(1, 13), fill_value=0)
        monthly["Unattributed Orders"] = monthly["Total Orders"] - monthly["Matched Orders"]
        monthly["Attributed %"] = ratio(monthly["Matched Orders"], monthly["Total Orders"], 100)
        monthly["Unattributed %"] = ratio(monthly["Unattributed Orders"], monthly["Total Orders"], 100)
        monthly["Known Source %"] = ratio(monthly["Known Source Orders"], monthly["Total Orders"], 100)
        if year == 2025:
            monthly[["Known Source Orders", "Known Source %", "Marketing Budget Proxy", "Monthly ROAS"]] = np.nan
        else:
            # Same monthly allocation rule as the approved Step 5 workbook:
            # activity costs in the month, proxy for distinct campaign budgets.
            activities["Month"] = normalize_dates(activities.Activity_Date).dt.month
            monthly["Marketing Budget Proxy"] = activities.groupby("Month").Activity_Cost.sum().reindex(range(1, 13), fill_value=0)
            if not np.isclose(monthly["Marketing Budget Proxy"].sum(), campaigns.Planned_Budget.sum()):
                raise ValueError("Monthly budget proxy does not reconcile to annual campaign budgets")
            monthly["Monthly ROAS"] = ratio(monthly["Matched Revenue"], monthly["Marketing Budget Proxy"])
        monthly["Year"] = year
        frames.append(monthly.reset_index(names="Month"))
    return pd.concat(frames, ignore_index=True), feedback_counts

def annual_values(monthly):
    result = {}
    for year, df in monthly.groupby("Year"):
        count = df["Total Orders"].sum()
        budget = df["Marketing Budget Proxy"].sum(min_count=1)
        result[year] = {"Sales Revenue": df["Sales Revenue"].sum(), "Total Orders": count,
                        "Attributed %": df["Matched Orders"].sum()/count*100,
                        "Unattributed %": df["Unattributed Orders"].sum()/count*100,
                        "Known Source %": df["Known Source Orders"].sum(min_count=1)/count*100,
                        "Monthly ROAS": df["Matched Revenue"].sum()/budget if pd.notna(budget) and budget > 0 else np.nan}
    return pd.DataFrame(result)

def fmt(v, unit):
    if pd.isna(v): return "N/A"
    if unit == "USD": return f"${v:,.2f}"
    if unit == "%": return f"{v:.2f}%"
    if unit == "x": return f"{v:.2f}x"
    return f"{v:,.0f}" if np.isclose(v, round(v)) else f"{v:,.2f}"

def change(before, after, unit):
    if pd.isna(before) or pd.isna(after): return "Newly measurable" if pd.isna(before) and pd.notna(after) else "N/A", "N/A"
    d = after-before
    amount = f"{d:+.2f} pp" if unit == "%" else f"{'+' if d>=0 else '−'}{fmt(abs(d),unit)}"
    return amount, f"{d/before*100:+.2f}%" if before != 0 else "N/A (zero baseline)"
