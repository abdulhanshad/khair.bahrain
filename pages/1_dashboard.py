from __future__ import annotations

import altair as alt
import streamlit as st

from core.metrics import compute
from core.sheets import load_sheet
from core.gold import load_gold, gold_positions
from ui.components import (
    topbar, page_header, kpi_card, progress_ring, pending_row, money, month_label,
)

topbar("Dashboard")

if "force_refresh" in st.session_state and st.session_state.force_refresh:
    st.session_state.force_refresh = False
    load_sheet(force=True)
    load_gold(force=True)

try:
    data = load_sheet()
except Exception as e:
    st.error(str(e))
    st.info("Check the URL in `core/config.py` and that the sheet is published as CSV.")
    st.stop()

gold = load_gold()
months = data["months"]
selected_month = months[-1]
m = compute(data, selected_month)

# ── Header ──
bar = st.columns([8, 1, 1.2, 1.5], vertical_alignment="center")
with bar[1]:
    if st.button("↻", help="Refresh data"):
        st.session_state.force_refresh = True
        st.cache_data.clear()
        st.rerun()
with bar[2]:
    st.button("Share", type="primary", key="share_top", on_click=lambda: st.toast("Share composer comes next build"))

page_header(
    "Group Fund · " + month_label(selected_month),
    "Dashboard",
    f"Connected to Google Sheets · refreshed {data['loaded_at']:%d %b %Y at %H:%M}",
)

# ── KPIs ──
gold_pnl = 0.0
gold_cost = 0.0
if gold:
    positions = gold_positions(gold, data["gold_purchase_values"])
    gold_pnl = sum(p["P/L"] for p in positions)
    gold_cost = sum(p["Cost"] for p in positions)
gold_pct = (gold_pnl / gold_cost * 100) if gold_cost else 0

c1, c2, c3, c4 = st.columns(4, gap="medium")
with c1:
    kpi_card(
        label="Total collected", value=m["total_collected"], icon="✦",
        hint=f"Across all months · {m['total']} members", featured=True,
    )
with c2:
    kpi_card(
        label="This month", value=m["month_collected"], icon="◷",
        hint=f"{m['paid']} of {m['total']} paid · target BHD {m['total']*data['monthly_fee']:.0f}",
    )
with c3:
    kpi_card(
        label="Outstanding", value=m["due_amount"], icon="!",
        hint=f"{m['due_count']} members to follow up",
        value_color="var(--danger)",
    )
with c4:
    kpi_card(
        label="Gold P/L", value=gold_pnl, icon="◆",
        hint=f"{gold_pct:+.1f}% vs cost" if gold_cost else "Gold rate unavailable",
        value_color="var(--warn)", signed=True,
    )

st.markdown("")

# ── Chart + ring ──
trend_col, prog_col = st.columns([1.6, 1], gap="medium")
with trend_col:
    st.html('<div class="khair-card" style="padding-bottom:8px"><h3>Collection trend</h3>'
            '<div class="sub">Monthly contributions vs target</div></div>')
    chart_df = data["monthly"].melt(
        id_vars=["Month"],
        value_vars=["Collected (BHD)", "Expected (BHD)"],
        var_name="Series", value_name="BHD",
    )
    chart = (
        alt.Chart(chart_df)
        .mark_line(point=alt.OverlayMarkDef(size=60, filled=True), strokeWidth=2.5)
        .encode(
            x=alt.X("Month:N", title=None, sort=months, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("BHD:Q", title="BHD", scale=alt.Scale(zero=True)),
            color=alt.Color(
                "Series:N",
                scale=alt.Scale(
                    domain=["Collected (BHD)", "Expected (BHD)"],
                    range=["#F43F5E", "#FBBF24"],
                ),
                legend=alt.Legend(orient="top", title=None),
            ),
            tooltip=["Month:N", "Series:N", alt.Tooltip("BHD:Q", format=",.2f")],
        )
        .properties(height=220)
        .configure_view(stroke=None)
        .configure_axis(
            gridColor="rgba(100,140,220,.08)", labelColor="#7B92B5",
            titleColor="#7B92B5", domainColor="#1A2B4D", tickColor="#1A2B4D",
        )
    )
    st.altair_chart(chart, width="stretch")

with prog_col:
    pct = round(m["completion"] * 100)
    st.html('<div class="khair-card"><h3>Monthly progress</h3>'
            f'<div class="sub">{month_label(selected_month)}</div>')
    progress_ring(pct, f"{m['paid']} of {m['total']} paid",
                  f"{m['due_count']} members pending · BHD {m['due_amount']:,.0f}")
    st.html('</div>')

st.markdown("")

# ── Pending + gold ──
pend_col, gold_col = st.columns([1.6, 1], gap="medium")
with pend_col:
    st.html('<div class="khair-card"><h3>Most pending members</h3>'
            '<div class="sub">Sorted by unpaid months through ' + month_label(selected_month) + '</div>')
    if not m["pending_details"]:
        st.success("Everyone is paid through the selected month. 🎉")
    else:
        for i, d in enumerate(m["pending_details"][:8]):
            st.html(pending_row(i + 1, d["Name"], d["Months"], d["Amount due"], i < 2))
    st.html('</div>')

with gold_col:
    st.html('<div class="khair-card"><h3>Gold portfolio</h3>'
            '<div class="sub">Live Bahrain rates · estimated</div>')
    if gold:
        positions = gold_positions(gold, data["gold_purchase_values"])
        if positions:
            items = "".join(
                f'<div class="khair-gold-item">'
                f'<div class="g-label">{p["Holding"]} · {p["Weight"]:g}g</div>'
                f'<div class="g-value">BHD {p["Value"]:,.2f}</div>'
                f'<div class="g-sub">BHD {p["Rate"]:.2f}/g · P/L {p["P/L"]:+.2f}</div>'
                f'</div>'
                for p in positions
            )
            total_val = sum(p["Value"] for p in positions)
            total_pnl = sum(p["P/L"] for p in positions)
            st.html(
                f'<div class="khair-gold-grid">{items}</div>'
                f'<div class="khair-gold-total"><span class="label">Total value</span>'
                f'<div><span class="delta">{total_pnl:+,.2f}</span>'
                f'<span class="value">BHD {total_val:,.2f}</span></div></div>'
            )
        else:
            st.info("Add numeric Gold 22k / Gold 24k purchase values to the sheet to see P/L.")
    else:
        st.info("Live Bahrain gold rates unavailable — try Refresh later.")
    st.html('</div>')