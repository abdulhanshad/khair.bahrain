"""Google Sheets fetch + parse."""
from __future__ import annotations

import csv
import io
import re
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

from .config import SHEET_CSV_URL, CACHE_TTL

MONTH_RE = re.compile(r"^[A-Za-z]{3}-\d{2}$")
MONEY_RE = re.compile(r"^[+-]?(?:\d[\d,]*\.?\d*|\.\d+)$")


def cell_number(value: str | None) -> float | None:
    if value is None:
        return None
    value = value.strip().replace("\u00a0", "")
    if not value or value in {"-", "–", "—"}:
        return None
    negative = value.startswith("(") and value.endswith(")")
    raw = value[1:-1] if negative else value
    raw = re.sub(r"\b(?:BHD|BD)\b", "", raw, flags=re.IGNORECASE).replace(",", "").strip()
    if not MONEY_RE.match(raw):
        return None
    number = float(raw)
    return -number if negative else number


def parse_sheet(text: str) -> dict:
    rows = list(csv.reader(io.StringIO(text.lstrip("\ufeff"))))
    header_index = next(
        (
            i for i, row in enumerate(rows)
            if any(c.strip().lower() == "name" for c in row)
            and sum(bool(MONTH_RE.match(c.strip())) for c in row) > 1
        ),
        None,
    )
    if header_index is None:
        raise ValueError("The CSV does not contain a Name column and month columns.")

    header = [c.strip() for c in rows[header_index]]
    name_index = next(i for i, c in enumerate(header) if c.lower() == "name")
    month_indices = [i for i, c in enumerate(header) if MONTH_RE.match(c)]
    months = [header[i] for i in month_indices]

    reg_idx = next((i for i, c in enumerate(header) if c.lower().startswith("reg")), None)
    phone_idx = next((i for i, c in enumerate(header) if re.search(r"phone|whats.?app|mobile|contact", c, re.I)), None)
    email_idx = next((i for i, c in enumerate(header) if re.search(r"e.?mail", c, re.I)), None)

    members = []
    next_row = header_index + 1
    for row in rows[next_row:]:
        name = row[name_index].strip() if name_index < len(row) else ""
        if not name:
            break
        payments = [cell_number(row[i] if i < len(row) else None) or 0.0 for i in month_indices]
        reg = cell_number(row[reg_idx]) if reg_idx is not None and reg_idx < len(row) else None
        phone = row[phone_idx].strip() if phone_idx is not None and phone_idx < len(row) else ""
        email = row[email_idx].strip() if email_idx is not None and email_idx < len(row) else ""
        member = {"Name": name, "Registration fee": reg or 0.0, "Phone": phone, "Email": email}
        member.update({m: a for m, a in zip(months, payments)})
        members.append(member)
        next_row += 1

    if not members:
        raise ValueError("The sheet has month headers but no member rows.")

    amounts = [m[month] for m in members for month in months if m[month] > 0]
    monthly_fee = float(pd.Series(amounts).median()) if amounts else 10.0

    ledger = {}
    gold_values = {22: None, 24: None}
    iban_no = ""
    labels = ("reg. fee", "meeting exp.", "total collection", "total outstanding",
              "gold", "kuri", "rounding", "balance")
    for row in rows[next_row:]:
        for idx, cell in enumerate(row):
            if re.fullmatch(r"iban\s*(?:no\.?|number)?\s*:?", cell.strip(), re.I):
                iban_no = next((c.strip() for c in row[idx + 1:] if c.strip()), iban_no)
            gm = re.search(r"\bgold\s*(22|24)\s*k\b", cell.strip(), re.I)
            if gm:
                v = next((p for c in row[idx + 1:] if (p := cell_number(c)) is not None), None)
                if v is not None:
                    gold_values[int(gm.group(1))] = v
        for idx, cell in enumerate(row):
            label = cell.strip().lower()
            if label in labels:
                v = next((p for c in row[idx + 1:] if (p := cell_number(c)) is not None), None)
                if v is not None:
                    ledger[label] = v
                break

    monthly = []
    for month in months:
        collected = sum(m[month] for m in members)
        monthly.append({
            "Month": month,
            "Collected (BHD)": collected,
            "Paid members": sum(m[month] > 0 for m in members),
            "Expected (BHD)": len(members) * monthly_fee,
        })

    return {
        "members": pd.DataFrame(members),
        "months": months,
        "monthly": pd.DataFrame(monthly),
        "ledger": ledger,
        "monthly_fee": monthly_fee,
        "gold_purchase_values": gold_values,
        "has_phone_column": phone_idx is not None,
        "has_email_column": email_idx is not None,
        "iban_no": iban_no,
        "has_iban_value": bool(iban_no),
        "loaded_at": datetime.now().astimezone(),
    }


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def fetch_sheet() -> dict:
    session = requests.Session()
    session.trust_env = False
    response = session.get(
        SHEET_CSV_URL,
        headers={"Cache-Control": "no-cache", "Pragma": "no-cache"},
        timeout=25,
    )
    response.raise_for_status()
    ct = response.headers.get("Content-Type", "").lower()
    if "csv" not in ct and "text/plain" not in ct:
        raise ValueError(f"Expected CSV data, received {ct or 'unknown content'}.")
    return parse_sheet(response.text)


def load_sheet(force: bool = False) -> dict:
    if force:
        fetch_sheet.clear()
    try:
        return fetch_sheet()
    except Exception as e:
        raise RuntimeError(
            "Couldn't reach Google Sheets. Check your internet connection and try Refresh."
        ) from e