"""Bahrain gold rate scrape."""
from __future__ import annotations

from datetime import datetime
from html.parser import HTMLParser

import requests
import streamlit as st

from .config import BAHRAIN_GOLD_URL, CACHE_TTL, HOLDINGS
from .sheets import cell_number


class _TableReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.rows, self.row, self.cell = [], [], [], []
        self.all_text = []
        self.in_table = self.in_row = self.in_cell = False

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.in_table, self.rows = True, []
        elif self.in_table and tag == "tr":
            self.in_row, self.row = True, []
        elif self.in_table and self.in_row and tag in {"td", "th"}:
            self.in_cell, self.cell = True, []

    def handle_data(self, data):
        if (cleaned := data.strip()):
            self.all_text.append(cleaned)
            if self.in_cell:
                self.cell.append(cleaned)

    def handle_endtag(self, tag):
        if self.in_table and self.in_cell and tag in {"td", "th"}:
            self.row.append(" ".join(self.cell).strip())
            self.in_cell = False
        elif self.in_table and self.in_row and tag == "tr":
            if self.row:
                self.rows.append(self.row)
            self.in_row = False
        elif tag == "table" and self.in_table:
            self.tables.append(self.rows)
            self.in_table = False


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def fetch_gold_rates() -> dict:
    session = requests.Session()
    session.trust_env = False
    response = session.get(BAHRAIN_GOLD_URL, timeout=25)
    response.raise_for_status()
    parser = _TableReader()
    parser.feed(response.text)
    rates = {}
    for table in parser.tables:
        for row in table:
            if not row:
                continue
            label = row[0].lower()
            karat = 24 if "24 carat" in label else 22 if "22 carat" in label else None
            if karat is None:
                continue
            avail = [v for c in row[1:4] if (v := cell_number(c)) is not None]
            if avail:
                rates[karat] = avail[-1]
    if 22 not in rates or 24 not in rates:
        raise ValueError("Could not find today's 22K and 24K Bahrain rates.")
    return {
        "22K": rates[22],
        "24K": rates[24],
        "rate_date": datetime.now().strftime("%d %b %Y"),
        "loaded_at": datetime.now().astimezone(),
        "source_url": BAHRAIN_GOLD_URL,
    }


def gold_positions(rates: dict | None, purchase_values: dict) -> list[dict]:
    if not rates or any(purchase_values.get(k) is None for k in (22, 24)):
        return []
    out = []
    for name, holding in HOLDINGS.items():
        rate = float(rates[f"{holding['karat']}K"])
        value = rate * holding["grams"]
        sheet_val = float(purchase_values[holding["karat"]])
        if sheet_val > 150:
            cost = sheet_val
            purchase_rate = cost / holding["grams"]
        else:
            purchase_rate = sheet_val
            cost = purchase_rate * holding["grams"]
        pnl = value - cost
        out.append({
            "Holding": name, "Weight": holding["grams"], "Rate": rate,
            "Purchase rate": purchase_rate, "Purchase input": sheet_val,
            "Cost": cost, "Value": value, "P/L": pnl,
            "P/L %": pnl / cost * 100 if cost else 0.0,
        })
    return out


def load_gold(force: bool = False) -> dict | None:
    if force:
        fetch_gold_rates.clear()
    try:
        return fetch_gold_rates()
    except Exception:
        return None