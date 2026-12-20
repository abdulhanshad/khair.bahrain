from __future__ import annotations

import streamlit as st

from core.sheets import load_sheet
from core.metrics import compute
from ui.components import topbar, page_header, kpi_card, money, month_label

topbar("Ledger")

try:
    data = load_sheet()
except Exception as e:
    st.error(str(e))
    st.stop()

months = data["months"]
selected_month = months[-1]
m = compute(data, selected_month)
ledger = data["ledger"]

page_header("Fund ledger · " + month_label(selected_month), "Ledger",
            "Values read from the ledger rows in the source sheet.")

items = [
    ("Balance", "balance"), ("Total collection", "total collection"),
    ("Total outstanding", "total outstanding"), ("Registration fees", "reg. fee"),
    ("Meeting expenses", "meeting exp."), ("Gold", "gold"),
    ("Kuri", "kuri"), ("Rounding", "rounding"),
]

c1, c2, c3, c4 = st.columns(4, gap="medium")
with c1:
    kpi_card(label="Balance", value=ledger.get("balance", 0) or 0, icon="◇",
             hint="From the fund ledger", featured=True)
with c2:
    kpi_card(label="Total collection", value=ledger.get("total collection", 0) or 0,
             icon="✦", hint="Across all months")
with c3:
    kpi_card(label="Total outstanding", value=ledger.get("total outstanding", 0) or 0,
             icon="!", hint="Pending from members", value_color="var(--danger)")
with c4:
    kpi_card(label="Gold value", value=ledger.get("gold", 0) or 0, icon="◆",
             hint="From ledger", value_color="var(--warn)")

st.markdown("")
st.markdown("### Ledger breakdown")
for label, key in items:
    val = ledger.get(key)
    st.markdown(f"**{label}** — {money(val) if val is not None else 'Not listed'}")

st.markdown("### Monthly totals")
monthly_view = data["monthly"].copy()
monthly_view["Month"] = monthly_view["Month"].map(month_label)
st.dataframe(monthly_view, hide_index=True, use_container_width=True)