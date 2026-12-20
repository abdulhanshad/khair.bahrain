"""Reusable HTML components + helpers."""
from __future__ import annotations

from urllib.parse import quote

import streamlit as st


def topbar(active: str = "Dashboard") -> None:
    links = [
        ("Dashboard", "/"),
        ("Members", "/members"),
        ("Ledger", "/ledger"),
        ("Gold", "/gold"),
        ("Reminders", "/reminders"),
        ("Reports", "/reports"),
    ]
    nav_html = "".join(
        f'<a href="{slug}" class="{"active" if label == active else ""}">{label}</a>'
        for label, slug in links
    )
    st.html(f"""
    <div class="khair-hero">
      <div class="khair-brand">
        <span class="khair-brand-mark">خ</span>
        <span>Khair</span>
        <span class="ar">خير</span>
      </div>
      <div class="khair-nav">{nav_html}</div>
    </div>
    """)


def page_header(eyebrow: str, title: str, subtitle: str = "") -> None:
    sub = f'<p class="khair-sub">{subtitle}</p>' if subtitle else ""
    st.html(f"""
    <div style="margin: 0 0 22px">
      <div class="khair-eyebrow">{eyebrow}</div>
      <h1 class="khair-h1">{title}</h1>
      {sub}
    </div>
    """)


def kpi_card(
    *, label: str, value: float, icon: str = "✦", hint: str = "",
    currency: str = "BHD", featured: bool = False,
    value_color: str | None = None, signed: bool = False,
) -> None:
    style = f"color:{value_color};" if value_color else ""
    cls = "khair-kpi primary" if featured else "khair-kpi"
    display = f"{value:+,.2f}" if signed else f"{value:,.2f}"
    st.html(f"""
      <div class="{cls}">
        <div class="head">
          <div class="label">{label}</div>
          <div class="ic">{icon}</div>
        </div>
        <div class="value" style="{style}">
          <span class="cur">{currency}</span>
          <span>{display}</span>
        </div>
        <div class="hint">{hint}</div>
      </div>
    """)


def progress_ring(percent: int, big: str, small: str) -> None:
    st.html(f"""
      <div class="khair-ring-wrap">
        <div class="khair-ring" style="--p:{percent}%">
          <span>{percent}%</span>
        </div>
        <div class="khair-ring-info">
          <div class="big">{big}</div>
          <div class="small">{small}</div>
          <div class="khair-bar"><div style="width:{percent}%"></div></div>
        </div>
      </div>
    """)


def pending_row(rank: int, name: str, months: list[str], due: float, is_top: bool) -> str:
    month_str = " · ".join(m.split("-")[0] for m in months)
    badge_cls = "danger" if len(months) >= 3 else "warn"
    return f"""
      <div class="khair-row {'top' if is_top else ''}">
        <div class="rank">{rank}</div>
        <div>
          <div class="name">{name}</div>
          <div class="months">{month_str}</div>
        </div>
        <span class="khair-badge {badge_cls}">{len(months)} months</span>
        <span class="khair-amount">BHD {due:.0f}</span>
      </div>
    """


def money(value: float, signed: bool = False) -> str:
    return f"{value:+,.2f}" if signed else f"{value:,.2f}"


def month_label(value: str) -> str:
    from datetime import datetime
    try:
        return datetime.strptime(value, "%b-%y").strftime("%b %Y")
    except ValueError:
        return value


def normalize_phone(value: str) -> str | None:
    import re
    digits = re.sub(r"\D", "", value)
    if digits.startswith("00"):
        digits = digits[2:]
    if len(digits) == 8:
        return "973" + digits
    if 10 <= len(digits) <= 15:
        return digits
    return None


def wa_link(phone: str, text: str) -> str:
    return f"https://wa.me/{phone}?text={quote(text)}"


def wa_group_link(text: str) -> str:
    return f"https://wa.me/?text={quote(text)}"