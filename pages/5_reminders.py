from __future__ import annotations

from urllib.parse import quote

import streamlit as st

from core.sheets import load_sheet
from core.metrics import compute
from ui.components import topbar, page_header, month_label, normalize_phone, wa_link

topbar("Reminders")

try:
    data = load_sheet()
except Exception as e:
    st.error(str(e))
    st.stop()

months = data["months"]
selected_month = months[-1]
m = compute(data, selected_month)
fee = data["monthly_fee"]
iban = data.get("iban_no", "")

page_header("Reminders · " + month_label(selected_month), "Reminders",
            "Send group updates and personal reminders.")

tab_group, tab_personal, tab_email = st.tabs(["Group update", "Personal reminder", "Email reminder"])

# ── Group update ──
with tab_group:
    st.markdown("### Group update message")
    lines = [
        f"🌿 *KHAIR GROUP FUND | {month_label(selected_month)}*",
        "Hi, Good Day!",
        "",
        "📊 *FUND SUMMARY*",
        f"💰 Total contributions: BHD {m['total_collected']:,.2f}",
        f"📅 This month collected: BHD {m['month_collected']:,.2f} ({m['paid']}/{m['total']} members)",
        f"⏳ Current month outstanding: {m['due_count']} members, BHD {m['due_amount']:,.2f}",
        f"💳 *IBAN No: {iban or 'Not listed'}*",
    ]
    if m["pending_details"]:
        listed = ", ".join(
            f"{d['Name']} ({d['Unpaid months']} months)" for d in m["pending_details"][:20]
        )
        lines.append("\n⏳ *PENDING THROUGH THIS MONTH*\n👥 " + listed)
    lines += ["", "Thanks and Regards,", "Khair Group Fund"]
    message = st.text_area("Message preview · edit before opening WhatsApp",
                           value="\n".join(lines), height=260, key="group_msg")
    st.link_button("Open WhatsApp draft",
                   f"https://wa.me/?text={quote(message)}",
                   icon=":material/chat:", type="primary")

# ── Personal reminder ──
with tab_personal:
    if not m["pending_details"]:
        st.success(f"Everyone is paid through {month_label(selected_month)}.")
    else:
        pick = st.selectbox("Choose a pending member",
                            [d["Name"] for d in m["pending_details"]],
                            key="rem_pick")
        row = data["members"].loc[data["members"]["Name"] == pick].iloc[0]
        unpaid = [mm for mm in m["months_to_date"] if float(row[mm]) <= 0]
        due = len(unpaid) * fee
        default_msg = (
            f"🌿 *Khair Group Fund | Contribution Reminder*\n\n"
            f"Hi, Good Day! {pick},\n\n"
            "A friendly reminder that our record shows the following contribution(s) pending:\n"
            f"📅 Months pending: {', '.join(month_label(mm) for mm in unpaid)}\n"
            f"🧾 Number of months: {len(unpaid)}\n"
            f"💰 Amount due: BHD {due:,.2f}\n\n"
            f"💳 *IBAN No: {iban or 'Not listed'}*\n\n"
            "If you have already paid, please disregard this message.\n\n"
            "Thanks and Regards,\nKhair Group Fund"
        )
        phone_val = str(row.get("Phone", "") or "")
        phone = st.text_input("WhatsApp number",
                              placeholder="Bahrain 8-digit number or full country-code number",
                              value=phone_val, key=f"rem_phone_{pick}")
        msg = st.text_area("Reminder message", value=default_msg, height=180,
                           key=f"rem_msg_{pick}")
        normalized = normalize_phone(phone)
        if normalized:
            st.link_button(f"Open WhatsApp reminder for {pick}",
                           wa_link(normalized, msg),
                           icon=":material/chat:", type="primary")
        else:
            st.caption("Enter a valid number — Bahrain 8-digit numbers get +973 automatically.")

# ── Email reminder ──
with tab_email:
    st.caption("Prepare a BCC email for pending members. Opens your email composer.")
    if not data["has_email_column"]:
        st.info("Add an `Email` column to the sheet to enable automatic recipient selection.")
    else:
        pending = [d for d in m["pending_details"]]
        if not pending:
            st.success(f"Everyone is paid through {month_label(selected_month)}.")
        else:
            email_opts = {}
            for d in pending:
                row = data["members"].loc[data["members"]["Name"] == d["Name"]].iloc[0]
                em = str(row.get("Email", "") or "").strip()
                if "@" in em:
                    email_opts[f"{d['Name']} · {em}"] = em
            if not email_opts:
                st.info("No pending members have a valid email address.")
            else:
                picks = st.multiselect("Pending members to remind",
                                       list(email_opts), default=list(email_opts),
                                       key="email_picks")
                subject = st.text_input("Subject",
                                        value=f"Khair contribution reminder · {month_label(selected_month)}",
                                        key="email_subj")
                body = st.text_area("Body", height=180,
                                    value=f"🌿 Khair Group Fund | {month_label(selected_month)}\n\n"
                                          f"This is a friendly reminder that our records show "
                                          f"pending contributions through {month_label(selected_month)}.\n\n"
                                          f"💳 IBAN: {iban or 'Not listed'}\n\n"
                                          f"Thanks and Regards,\nKhair Group Fund",
                                    key="email_body")
                if picks:
                    recipients = [email_opts[p] for p in picks]
                    mailto = f"mailto:?bcc={quote(','.join(recipients))}&subject={quote(subject)}&body={quote(body)}"
                    st.link_button(f"Send email · {len(picks)} member(s)",
                                   mailto, icon=":material/send:", type="primary")