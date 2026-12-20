"""Derived dashboard metrics."""
from __future__ import annotations

import pandas as pd


def compute(data: dict, selected_month: str) -> dict:
    members: pd.DataFrame = data["members"]
    months: list[str] = data["months"]
    fee: float = data["monthly_fee"]
    month_pos = months.index(selected_month)
    months_to_date = months[: month_pos + 1]

    paid = int((members[selected_month] > 0).sum())
    total = len(members)
    due_count = total - paid
    due_amount = due_count * fee
    total_collected = float(members[months].sum().sum())
    month_collected = float(members[selected_month].sum())
    unpaid_counts = members[months_to_date].le(0).sum(axis=1)

    pending = []
    for idx, row in members.iterrows():
        unpaid_months = [m for m in months_to_date if float(row[m]) <= 0]
        if unpaid_months:
            pending.append({
                "Name": row["Name"], "Unpaid months": len(unpaid_months),
                "Months": unpaid_months, "Amount due": len(unpaid_months) * fee,
                "_idx": idx,
            })
    pending.sort(key=lambda d: (-d["Unpaid months"], d["Name"].lower()))

    return {
        "selected_month": selected_month, "months_to_date": months_to_date,
        "paid": paid, "total": total, "due_count": due_count,
        "due_amount": due_amount, "total_collected": total_collected,
        "month_collected": month_collected,
        "completion": paid / total if total else 0,
        "pending_details": pending, "unpaid_counts": unpaid_counts,
    }