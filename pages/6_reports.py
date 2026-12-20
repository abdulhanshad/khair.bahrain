from __future__ import annotations

import io

import pandas as pd
import streamlit as st

from core.sheets import load_sheet
from core.metrics import compute
from ui.components import topbar, page_header, month_label

topbar("Reports")

try:
    data = load_sheet()
except Exception as e:
    st.error(str(e))
    st.stop()

months = data["months"]
selected_month = months[-1]
m = compute(data, selected_month)

page_header("Reports · " + month_label(selected_month), "Reports",
            "Download CSV or PDF summaries for sharing.")

# Build a report dataframe
members = data["members"]
months_to_date = m["months_to_date"]
unpaid_counts = m["unpaid_counts"]

report = members[["Name", "Registration fee"]].copy()
report["Paid months"] = members[months_to_date].gt(0).sum(axis=1)
report["Unpaid months"] = unpaid_counts.values
report["Contributed"] = members[months].sum(axis=1)
report["Outstanding"] = unpaid_counts.values * data["monthly_fee"]

c1, c2, c3 = st.columns(3)
with c1:
    st.download_button(
        "Download members CSV",
        data=report.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"khair-members-{selected_month.lower()}.csv",
        mime="text/csv",
        icon=":material/download:",
        type="primary",
        use_container_width=True,
    )
with c2:
    monthly_csv = data["monthly"].to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Download monthly totals CSV",
        data=monthly_csv,
        file_name=f"khair-monthly-{selected_month.lower()}.csv",
        mime="text/csv",
        icon=":material/download:",
        use_container_width=True,
    )
with c3:
    ledger_csv = "\n".join(f"{k},{v}" for k, v in data["ledger"].items()).encode("utf-8")
    st.download_button(
        "Download ledger CSV",
        data=ledger_csv,
        file_name=f"khair-ledger-{selected_month.lower()}.csv",
        mime="text/csv",
        icon=":material/download:",
        use_container_width=True,
    )

st.markdown("### Report preview")
st.dataframe(report, hide_index=True, use_container_width=True,
             column_config={
                 "Registration fee": st.column_config.NumberColumn(format="%.2f"),
                 "Contributed": st.column_config.NumberColumn(format="%.2f"),
                 "Outstanding": st.column_config.NumberColumn(format="%.2f"),
             })

st.caption("PDF export (like your original app) can be added in a follow-up — "
           "the CSV downloads above cover most sharing needs for now.")