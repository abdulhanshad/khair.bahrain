from __future__ import annotations

import streamlit as st

from core.sheets import load_sheet
from core.metrics import compute
from ui.components import topbar, page_header, money, month_label

topbar("Members")

try:
    data = load_sheet()
except Exception as e:
    st.error(str(e))
    st.stop()

members = data["members"]
months = data["months"]
fee = data["monthly_fee"]
selected_month = months[-1]
m = compute(data, selected_month)

page_header("Members · " + month_label(selected_month), "Members",
            "Search, filter, and inspect payment history.")

# Filters
search_col, month_col, status_col = st.columns([1.4, 1, 1], gap="medium")
with search_col:
    search = st.text_input("Search by name", placeholder="e.g. Ahmed", key="mem_search")
with month_col:
    sel_month = st.selectbox("Month", months, index=len(months) - 1,
                             format_func=month_label, key="mem_month")
with status_col:
    status = st.segmented_control("Status", ["Everyone", "Pending", "Paid"],
                                  default="Everyone", key="mem_status")

months_to_date = months[: months.index(sel_month) + 1]
unpaid_counts = members[months_to_date].le(0).sum(axis=1)

view = members[["Name", "Registration fee"]].copy()
view["Paid months"] = members[months_to_date].gt(0).sum(axis=1)
view["Unpaid months"] = unpaid_counts.values
view["Total contributed"] = members[months].sum(axis=1)
view["This month"] = members[sel_month].map(lambda a: "Paid" if a > 0 else "Pending")
view["Outstanding"] = unpaid_counts.values * fee

if search.strip():
    view = view[view["Name"].str.contains(search.strip(), case=False, na=False)]
if status == "Pending":
    view = view[view["This month"] == "Pending"]
elif status == "Paid":
    view = view[view["This month"] == "Paid"]

view = view.sort_values("Unpaid months", ascending=False)

st.dataframe(
    view,
    hide_index=True,
    height=460,
    column_config={
        "Registration fee": st.column_config.NumberColumn("Reg fee (BHD)", format="%.2f"),
        "Total contributed": st.column_config.NumberColumn("Contributed (BHD)", format="%.2f"),
        "Outstanding": st.column_config.NumberColumn("Outstanding (BHD)", format="%.2f"),
    },
)

st.download_button(
    "Download member list (CSV)",
    data=view.to_csv(index=False).encode("utf-8-sig"),
    file_name=f"khair-members-{sel_month.lower()}.csv",
    mime="text/csv",
    icon=":material/download:",
)

# Per-member drill-down
if len(view) > 0:
    st.markdown("### Member detail")
    pick = st.selectbox("Choose a member to inspect", view["Name"].tolist(),
                        key="mem_detail_pick")
    row = members.loc[members["Name"] == pick].iloc[0]
    cols = st.columns([1, 1, 1, 1])
    paid_n = int(sum(row[mm] > 0 for mm in months_to_date))
    unpaid_n = len(months_to_date) - paid_n
    cols[0].metric("Paid months", paid_n)
    cols[1].metric("Unpaid months", unpaid_n)
    cols[2].metric("Total paid", f"BHD {float(members.loc[members['Name']==pick, months].sum().sum()):,.2f}")
    cols[3].metric("Outstanding", f"BHD {unpaid_n * fee:,.2f}")

    month_grid = "".join(
        f'<div style="padding:8px;border-radius:8px;text-align:center;'
        f'background:{"var(--success-soft)" if row[mm] > 0 else "var(--danger-soft)"};'
        f'border:1px solid var(--border);font-size:12px;font-weight:600">'
        f'<div style="font-size:10px;color:var(--muted);text-transform:uppercase">{month_label(mm)}</div>'
        f'<div>{"✓ Paid" if row[mm] > 0 else "✕"}</div></div>'
        for mm in months
    )
    st.html(f'<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:6px;margin-top:12px">{month_grid}</div>')