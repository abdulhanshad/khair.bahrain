from __future__ import annotations

import streamlit as st

from core.sheets import load_sheet
from core.gold import load_gold, gold_positions
from ui.components import topbar, page_header, kpi_card, money, month_label

topbar("Gold")

try:
    data = load_sheet()
except Exception as e:
    st.error(str(e))
    st.stop()

gold = load_gold()
page_header("Gold portfolio", "Gold",
            f"Live Bahrain rates · {gold['rate_date'] if gold else 'unavailable'}")

if not gold:
    st.warning("Live Bahrain gold rates are unavailable right now. "
               "Add a manual override later in Settings, or try Refresh.")
    st.stop()

positions = gold_positions(gold, data["gold_purchase_values"])
if not positions:
    st.info("Add numeric purchase values next to `Gold 22k` and `Gold 24k` in the sheet to calculate P/L.")
    st.stop()

total_value = sum(p["Value"] for p in positions)
total_cost = sum(p["Cost"] for p in positions)
total_pnl = sum(p["P/L"] for p in positions)
total_pct = total_pnl / total_cost * 100 if total_cost else 0

c1, c2, c3 = st.columns(3, gap="medium")
with c1:
    kpi_card(label="Combined gold value", value=total_value, icon="◉",
             hint="Current Bahrain rate estimate", featured=True)
with c2:
    kpi_card(label="Combined P/L", value=total_pnl, icon="◆", signed=True,
             hint=f"{total_pct:+.2f}% vs purchase cost", value_color="var(--warn)")
with c3:
    kpi_card(label="P/L per member", value=total_pnl / len(data["members"]),
             icon="◇", signed=True,
             hint=f"Equal share across {len(data['members'])} members",
             value_color="var(--warn)")

st.markdown("")
for p in positions:
    with st.container(border=True):
        cols = st.columns([1.4, 1, 1, 1, 1])
        cols[0].markdown(f"**{p['Holding']}**  \n{p['Weight']:g} g")
        cols[1].metric("Live rate", f"BHD {p['Rate']:.2f}/g")
        cols[2].metric("Purchase rate", f"BHD {p['Purchase rate']:.2f}/g")
        cols[3].metric("Value", f"BHD {p['Value']:,.2f}")
        cols[4].metric("P/L", f"{p['P/L']:+,.2f}", delta=f"{p['P/L %']:+.2f}%")

st.caption("Reference-rate estimate. Shop buyback prices, spreads, and workmanship can differ.")