from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="Khair · Group Fund",
    page_icon=":material/savings:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from ui.theme import inject_theme

inject_theme()

pages = [
    st.Page("pages/1_dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True),
    st.Page("pages/2_members.py", title="Members", icon=":material/groups:"),
    st.Page("pages/3_ledger.py", title="Ledger", icon=":material/account_balance_wallet:"),
    st.Page("pages/4_gold.py", title="Gold", icon=":material/diamond:"),
    st.Page("pages/5_reminders.py", title="Reminders", icon=":material/campaign:"),
    st.Page("pages/6_reports.py", title="Reports", icon=":material/picture_as_pdf:"),
]

nav = st.navigation(pages, position="hidden")
nav.run()