import pandas as pd
import streamlit as st
from helpers import fetch_leads, send_mail, send_daily_digest
from ui_parts import apply_theme, pay_popup, render_login

st.set_page_config(page_title="LeadPulse AI", page_icon="⚡", layout="wide")
OR_KEY, SRP_KEY = st.secrets.get("OPENROUTER_API_KEY", ""), st.secrets.get("SERPER_API_KEY", "")
RZP_IND = st.secrets.get("RAZORPAY_INDIVIDUAL_URL", "https://razorpay.com")
RZP_BIZ = st.secrets.get("RAZORPAY_BUSINESS_URL", "https://razorpay.com")

for k, v in [("user", None), ("leads", []), ("plan", "Free Trial (2 Free Sends)"), ("daily_on", False), ("daily_q", "SaaS startups in Chennai")]:
    st.session_state.setdefault(k, v)

apply_theme()
if not st.session_state.user:
    render_login()
    st.stop()

is_paid = not st.session_state.plan.startswith("Free Trial")
with st.sidebar:
    st.title("⚡ LeadPulse AI")
    st.caption(f"Signed in as **{st.session_state.user}**")
    st.info(f"**Active Plan:** {st.session_state.plan}")
    if st.button("💎 Upgrade / Payment Links", use_container_width=True):
        pay_popup(RZP_IND, RZP_BIZ)
    offer = st.text_input("Your Core Offer", "We build 24/7 AI automation agents that save teams 20+ hours/week.")
    n_leads = st.slider("Leads per search", 1, 10, 5)
    snd_email = st.text_input("Sender Gmail", placeholder="you@gmail.com")
    app_pwd = st.text_input("16-Letter App Password", type="password")
    if st.button("Log Out", use_container_width=True):
        st.session_state.user = None
        st.rerun()

h1, h2 = st.columns((4, 1))
h1.markdown(f'<div class="grad-banner"><h1>⚡ Welcome back, {st.session_state.user}</h1><p>Your live outreach metrics, lead discovery engine, and daily automated updates.</p></div>', unsafe_allow_html=True)
with h2:
    st.write(""); st.write("")
    if st.button("💎 Plans\n₹1,500 | ₹29,999", use_container_width=True):
        pay_popup(RZP_IND, RZP_BIZ)

leads = st.session_state.leads
tot, em_ok, snt_ok = len(leads), sum(1 for x in leads if x["email"]), sum(1 for x in leads if x["sent"])
k1, k2, k3, k4 = st.columns(4)
k1.metric("🏢 Companies Found", tot); k2.metric("📧 Emails Extracted", em_ok); k3.metric("⏳ Pending Sends", tot - snt_ok); k4.metric("🚀 Emails Sent", snt_ok)

with st.expander("📅 Daily Automated Lead Updates (Paid Feature)", expanded=is_paid):
    if not is_paid:
        st.warning("🔒 Daily Automated Lead Reports are included in Individual (₹1,500/mo) and Business (₹29,999/mo) plans.")
        if st.button("🔓 Unlock Daily Updates Now"):
            pay_popup(RZP_IND, RZP_BIZ)
    else:
        d1, d2, d3 = st.columns((2.5, 1.5, 1))
        st.session_state.daily_q = d1.text_input("Saved Daily Target Niche", value=st.session_state.daily_q)
        digest_to = d2.text_input("Send Daily Digest To", value=snd_email, placeholder="founder@company.com")
        st.session_state.daily_on = d3.toggle("Auto-Daily Active", value=st.session_state.daily_on)
        if st.button("📨 Send Today's Daily Update Now"):
            if not snd_email or not app_pwd or not digest_to:
                st.error("Enter Sender Gmail & 16-Letter App Password in the sidebar first!")
            else:
                with st.spinner("Generating & emailing today's fresh lead report..."):
                    fresh = fetch_leads(st.session_state.daily_q, n_leads, offer, OR_KEY, SRP_KEY)
                    st.session_state.leads = fresh
                    send_daily_digest(snd_email, app_pwd, digest_to, st.session_state.daily_q, fresh)
                st.success(f"📬 Today's Daily Update ({len(fresh)} leads) sent to {digest_to}!")

sc, bc = st.columns((4, 1))
q = sc.text_input("Search", placeholder="e.g., Luxury interior designers in Chennai, Dental clinics in Dallas", label_visibility="collapsed")
if bc.button("🚀 Find & Draft", use_container_width=True):
    if not OR_KEY or not SRP_KEY:
        st.error("Add OPENROUTER_API_KEY and SERPER_API_KEY in Secrets first!")
    elif not q:
        st.warning("Type who you want to sell to above!")
    else:
        with st.spinner("Scanning verified websites & crafting pitches..."):
            st.session_state.leads = fetch_leads(q, n_leads, offer, OR_KEY, SRP_KEY)
        st.rerun()

if leads:
    st.divider()
    tl, tr = st.columns((3, 1))
    tl.subheader(f"🔥 Verified Prospects ({len(leads)})")
    tr.download_button("📥 Export CSV", pd.DataFrame(leads).to_csv(index=False).encode("utf-8"), "leads.csv", "text/csv", use_container_width=True)
    for idx, ld in enumerate(leads):
        with st.container(border=True):
            cl, cr = st.columns((1, 2))
            cl.markdown("✅ **SENT**" if ld["sent"] else ("🟢 **EMAIL FOUND**" if ld["email"] else "🟠 **ENTER EMAIL**"))
            cl.markdown(f"### {ld['business']}\n🌐 [Official Website]({ld['website']})")
            to_e = cl.text_input("Recipient Email", value=ld["email"], key=f"to_{idx}")
            sb = cr.text_input("Subject", value=ld["subject"], key=f"sb_{idx}")
            bd = cr.text_area("Email Pitch", value=ld["body"], height=105, key=f"bd_{idx}")
            if ld["sent"]:
                cr.success(f"Sent to {to_e}!")
            elif cr.button("🚀 Send Email Now", key=f"btn_{idx}"):
                if not is_paid and snt_ok >= 2:
                    pay_popup(RZP_IND, RZP_BIZ)
                elif not snd_email or not app_pwd:
                    cr.error("Enter Gmail & App Password in sidebar first!")
                elif not to_e or "@" not in to_e:
                    cr.error("Enter a valid recipient email!")
                else:
                    try:
                        send_mail(snd_email, app_pwd, to_e, sb, bd)
                        st.session_state.leads[idx]["sent"] = True
                        st.rerun()
                    except Exception as e:
                        cr.error(f"Error: {e}")
