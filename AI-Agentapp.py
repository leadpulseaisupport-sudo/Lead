import datetime, json, os, time, urllib.parse
import pandas as pd
import streamlit as st
from helpers import fetch_leads
from ui_parts import apply_theme, pay_popup, render_home, render_login

st.set_page_config(page_title="LeadPulse AI", page_icon="logo.png", layout="wide")
OR_KEY, SRP_KEY = st.secrets.get("OPENROUTER_API_KEY", ""), st.secrets.get("SERPER_API_KEY", "")
RZP_IND = st.secrets.get("RAZORPAY_INDIVIDUAL_URL", "https://razorpay.com")
RZP_BIZ = st.secrets.get("RAZORPAY_BUSINESS_URL", "https://razorpay.com")

cur_mo = datetime.date.today().strftime("%Y-%m")
saved = json.load(open("profile.json")) if os.path.exists("profile.json") else {}
if saved.get("month") != cur_mo:
    saved["used"], saved["month"] = 0, cur_mo

defaults = {
    "user": saved.get("user"),
    "leads": [],
    "batch": 0,
    "last_q": "",
    "plan": saved.get("plan", "Free Trial (2 Free Sends)"),
    "used": saved.get("used", 0),
    "month": cur_mo,
    "page": "Home",
    "role": saved.get("role", ""),
    "offer": saved.get("offer", ""),
    "tone": saved.get("tone", "Warm & Friendly"),
    "daily_on": False,
    "daily_q": "",
}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)

def save_prof():
    json.dump({
        "user": st.session_state.user,
        "role": st.session_state.role,
        "offer": st.session_state.offer,
        "tone": st.session_state.tone,
        "plan": st.session_state.plan,
        "used": st.session_state.used,
        "month": st.session_state.month,
    }, open("profile.json", "w"))

apply_theme()
if not st.session_state.user:
    render_login()
    st.stop()

is_paid = not st.session_state.plan.startswith("Free Trial")
is_biz = st.session_state.plan.startswith("Business")
PAGES = ("Home", "Find Leads", "Plans & Upgrade")
if st.session_state.page not in PAGES:
    st.session_state.page = "Home"

with st.sidebar:
    if os.path.exists("logo.png"):
        st.image("logo.png", use_container_width=True)
    st.title("LeadPulse AI")
    nav = st.radio("Navigation", PAGES, index=PAGES.index(st.session_state.page), label_visibility="collapsed")
    if nav != st.session_state.page:
        st.session_state.page = nav
        st.rerun()
    st.divider()
    st.subheader("Saved Profile")
    new_user = st.text_input("Your Name", value=st.session_state.user)
    new_role = st.text_input("Your Business", value=st.session_state.role, placeholder="e.g., Curtains")
    new_offer = st.text_input("What You Offer", value=st.session_state.offer, placeholder="e.g., Custom curtains")
    new_tone = st.selectbox("Email Tone", ("Warm & Friendly", "Direct & Executive", "Consultative"), index=("Warm & Friendly", "Direct & Executive", "Consultative").index(st.session_state.tone))
    if (new_user, new_role, new_offer, new_tone) != (st.session_state.user, st.session_state.role, st.session_state.offer, st.session_state.tone):
        st.session_state.user, st.session_state.role, st.session_state.offer, st.session_state.tone = new_user, new_role, new_offer, new_tone
        st.session_state.leads, st.session_state.last_q = [], ""
        save_prof()
        st.rerun()
    save_prof()
    st.caption(f"Plan: **{st.session_state.plan}**")
    if is_biz:
        st.caption("Quota: **Unlimited Leads**")
    elif is_paid:
        st.progress(min(st.session_state.used / 300, 1.0), text=f"Leads: {st.session_state.used} / 300")
    if st.button("Log Out", use_container_width=True):
        if os.path.exists("profile.json"):
            os.remove("profile.json")
        st.session_state.user = None
        st.rerun()

if st.session_state.page == "Home":
    render_home(st.session_state.user)
elif st.session_state.page == "Plans & Upgrade":
    st.markdown('<div class="grad-banner"><h1>Membership Plans</h1><p>Scale outreach with unlimited leads, custom tones, and daily prospect feeds.</p></div>', unsafe_allow_html=True)
    p1, p2 = st.columns(2)
    p1.markdown('<div class="feat-card"><h3>Individual Plan</h3><p>Up to <b>300 leads/month</b> + daily feeds for solo founders.</p></div>', unsafe_allow_html=True)
    p2.markdown('<div class="feat-card"><h3>Business Plan</h3><p><b>Unlimited leads</b> + priority daily feeds for sales teams.</p></div>', unsafe_allow_html=True)
    st.write("")
    if st.button("View Pricing & Activate Plan →", use_container_width=True):
        pay_popup(RZP_IND, RZP_BIZ)
else:
    st.markdown(f'<div class="grad-banner"><h1>Lead Generator</h1><p>Pitching as <b>{st.session_state.user}</b> • <b>{st.session_state.role or "Set business"}</b> • <b>{st.session_state.offer or "Set offer"}</b></p></div>', unsafe_allow_html=True)
    leads = st.session_state.leads
    tot, em_ok, snt_ok = len(leads), sum(1 for x in leads if x["email"]), sum(1 for x in leads if x["sent"])
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Found", tot)
    k2.metric("Emails", em_ok)
    k3.metric("Ready", tot - snt_ok)
    k4.metric("Sent", snt_ok)

    with st.expander("Daily Automated Lead Feed (Paid Feature)", expanded=False):
        if not is_paid:
            st.warning("Included in Individual & Business plans.")
            if st.button("Unlock Daily Feed"):
                pay_popup(RZP_IND, RZP_BIZ)
        else:
            d1, d2 = st.columns((3, 1))
            st.session_state.daily_q = d1.text_input("Daily Niche", value=st.session_state.daily_q, placeholder="e.g., Interior designers in Chennai")
            st.session_state.daily_on = d2.toggle("Auto-Daily", value=st.session_state.daily_on)
            if st.button("Pull Today's Fresh Batch"):
                if not is_biz and st.session_state.used >= 300:
                    pay_popup(RZP_IND, RZP_BIZ)
                elif not st.session_state.role or not st.session_state.offer or not st.session_state.daily_q:
                    st.error("Complete your profile and daily niche first!")
                else:
                    sz = 10 if is_biz else min(5, 300 - st.session_state.used)
                    with st.spinner("Pulling fresh batch..."):
                        st.session_state.batch = int(time.time())
                        st.session_state.leads = fetch_leads(st.session_state.daily_q, sz, st.session_state.user, st.session_state.role, st.session_state.offer, st.session_state.tone, OR_KEY, SRP_KEY)
                        st.session_state.used += len(st.session_state.leads)
                        save_prof()
                    st.rerun()

    sc, nc, bc = st.columns((3.5, 0.8, 1.2))
    q = sc.text_input("Target Niche", placeholder="Type target businesses (e.g., Interior designers in Chennai)...", label_visibility="collapsed")
    n_leads = nc.selectbox("Count", (3, 5, 8, 10), index=1, label_visibility="collapsed")
    if bc.button("Find & Draft", use_container_width=True) or (q.strip() and q.strip() != st.session_state.last_q):
        if not OR_KEY or not SRP_KEY:
            st.error("Add API keys in Secrets first!")
        elif is_paid and not is_biz and st.session_state.used >= 300:
            pay_popup(RZP_IND, RZP_BIZ)
        elif not st.session_state.role or not st.session_state.offer:
            st.warning("Fill in Your Business and What You Offer in the sidebar first!")
        elif q.strip():
            st.session_state.last_q = q.strip()
            req_n = n_leads if (is_biz or not is_paid) else min(n_leads, 300 - st.session_state.used)
            with st.spinner("Scanning websites & drafting pitches..."):
                st.session_state.batch = int(time.time())
                st.session_state.leads = fetch_leads(q.strip(), req_n, st.session_state.user, st.session_state.role, st.session_state.offer, st.session_state.tone, OR_KEY, SRP_KEY)
                if is_paid:
                    st.session_state.used += len(st.session_state.leads)
                    save_prof()
            st.rerun()

    if leads:
        st.divider()
        tl, tr = st.columns((3, 1))
        tl.subheader(f"Verified Prospects ({len(leads)})")
        tr.download_button("Export CSV", pd.DataFrame(leads).to_csv(index=False).encode("utf-8"), "leads.csv", "text/csv", use_container_width=True)
        b_id = st.session_state.batch
        for idx, ld in enumerate(leads):
            with st.container(border=True):
                cl, cr = st.columns((1, 2))
                cl.markdown("✅ **SENT**" if ld["sent"] else ("🟢 **EMAIL FOUND**" if ld["email"] else "🟠 **NO EMAIL FOUND**"))
                cl.markdown(f"### {ld['business']}\n[Official Website]({ld['website']})")
                to_e = cl.text_input("Recipient Email", value=ld["email"] or "Sorry, couldn't find email", key=f"to_{b_id}_{idx}")
                clean_to = "" if "couldn't find" in to_e.lower() else to_e.strip()
                sb = cr.text_input("Subject", value=ld["subject"], key=f"sb_{b_id}_{idx}")
                bd = cr.text_area("Email Pitch", value=ld["body"], height=180, key=f"bd_{b_id}_{idx}")
                if not is_paid and snt_ok >= 2 and not ld["sent"]:
                    if cr.button("Unlock More Sends (Upgrade)", key=f"lk_{b_id}_{idx}", use_container_width=True):
                        pay_popup(RZP_IND, RZP_BIZ)
                else:
                    mail_url = f"mailto:{urllib.parse.quote(clean_to)}?subject={urllib.parse.quote(sb)}&body={urllib.parse.quote(bd)}"
                    b1, b2 = cr.columns((2, 1))
                    b1.link_button("Open & Send Email →", mail_url, use_container_width=True)
                    if not ld["sent"]:
                        if b2.button("✓ Mark Sent", key=f"mk_{b_id}_{idx}", use_container_width=True):
                            st.session_state.leads[idx]["sent"] = True
                            st.rerun()
                    else:
                        fu_bd = f"Hi {ld['business']} team,\n\nFloating this back up—would love to know if you're open to a quick chat about {st.session_state.role}.\n\nBest,\n{st.session_state.user}"
                        fu_url = f"mailto:{urllib.parse.quote(clean_to)}?subject={urllib.parse.quote('Re: ' + sb)}&body={urllib.parse.quote(fu_bd)}"
                        b2.link_button("Follow Up", fu_url, use_container_width=True)