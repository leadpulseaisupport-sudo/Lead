import streamlit as st

def apply_theme():
    st.markdown("""<style>
    .stApp{background:radial-gradient(circle at top right,#0a2e36 0%,#041017 55%,#030b10 100%);color:#f0fdf4}
    .grad-banner{background:linear-gradient(120deg,#059669 0%,#0284c7 55%,#d97706 100%);padding:1.8rem 2rem;border-radius:18px;margin-bottom:1.2rem;box-shadow:0 12px 30px rgba(2,132,199,.28)}
    .grad-banner h1,.grad-banner p{color:#fff;margin:0}.grad-banner p{margin-top:.4rem;opacity:.95;font-size:1.05rem}
    .feat-card{background:rgba(8,47,73,.55);border:1px solid #0284c7;border-radius:14px;padding:1.2rem;height:100%}
    .plan-ind{background:linear-gradient(160deg,#082f49,#061826);border:2px solid #06b6d4;border-radius:14px;padding:1.2rem}
    .plan-biz{background:linear-gradient(160deg,#064e3b,#042f2e);border:2px solid #f59e0b;border-radius:14px;padding:1.2rem}
    div.stButton>button{background:linear-gradient(90deg,#10b981,#0284c7);color:#fff;border:none;border-radius:10px;font-weight:700}
    [data-testid="stSidebar"] [role="radiogroup"]{gap:1.1rem;padding:0.6rem 0}
    [data-testid="stSidebar"] [role="radiogroup"] label p{font-size:1.05rem;font-weight:600;letter-spacing:0.2px}
    [data-testid="InputInstructions"]{display:none !important}
    </style>""", unsafe_allow_html=True)

@st.dialog("🚀 Upgrade LeadPulse AI — Choose Your Plan", width="large")
def pay_popup(rzp_ind, rzp_biz):
    st.caption("Pay securely via Razorpay / UPI, then click Activate below to unlock unlimited leads & Daily Updates.")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="plan-ind"><span style="background:#06b6d4;color:#041017;padding:2px 9px;border-radius:12px;font-weight:800;font-size:.75rem">INDIVIDUAL PLAN</span><h3 style="color:#fff;margin-top:.5rem">Solo Creator & Freelancer</h3><h2 style="color:#38bdf8">₹1,500 <span style="font-size:.9rem;color:#94a3b8">/ month</span></h2><ul style="color:#e0f2fe;font-size:.88rem"><li><b>300 Verified Leads</b> & website scans / mo</li><li><b>Daily Lead Feed</b> (5 fresh prospects/day)</li><li><b>1-Click Gmail Compose</b> + AI pitch writer</li><li><b>CSV Export</b> for your CRM</li></ul></div>', unsafe_allow_html=True)
        st.link_button("💳 Pay ₹1,500 via Razorpay / UPI →", rzp_ind, use_container_width=True)
        if st.button("✅ I Paid ₹1,500 — Activate Individual", key="bi", use_container_width=True):
            st.session_state.plan = "Individual (₹1,500/mo)"
            st.rerun()
    with c2:
        st.markdown('<div class="plan-biz"><span style="background:#f59e0b;color:#041017;padding:2px 9px;border-radius:12px;font-weight:800;font-size:.75rem">BUSINESS PLAN</span><h3 style="color:#fff;margin-top:.5rem">Growth Team & Enterprise</h3><h2 style="color:#fbbf24">₹29,999 <span style="font-size:.9rem;color:#a7f3d0">/ month</span></h2><ul style="color:#ecfdf5;font-size:.88rem"><li><b>Unlimited Verified Leads</b> & deep site crawling</li><li><b>Daily Priority Feed</b> (up to 25 leads/day)</li><li><b>Up to 10 Team Seats</b> & custom brand tone</li><li><b>Priority WhatsApp Support</b></li></ul></div>', unsafe_allow_html=True)
        st.link_button("💳 Pay ₹29,999 via Razorpay / UPI →", rzp_biz, use_container_width=True)
        if st.button("✅ I Paid ₹29,999 — Activate Business", key="bc", use_container_width=True):
            st.session_state.plan = "Business (₹29,999/mo)"
            st.rerun()

def render_login():
        import os
        if os.path.exists("logo.png"):
            _, l_mid, _ = st.columns((1.6, 1, 1.6))
            l_mid.image("logo.png", use_container_width=True)
        st.markdown('<div class="grad-banner"><h1>⚡ LeadPulse AI</h1><p>Smart lead discovery. Effortless Gmail outreach.</p></div>', unsafe_allow_html=True)
        _, mid, _ = st.columns((1, 1.3, 1))
        with mid:
          t_in, t_up = st.tabs(("🔐 Log In", "✨ Sign Up"))
        with t_in:
            em_in = st.text_input("Work Email", key="li_e")
            pw_in = st.text_input("Password", type="password", key="li_p")
            if st.button("Enter Dashboard →", key="li_b", use_container_width=True):
                if em_in and pw_in:
                    st.session_state.user = em_in.split("@").pop(0).title()
                    st.rerun()
                else:
                    st.error("Enter your email and password.")
        with t_up:
            nm_up = st.text_input("Full Name", key="su_n")
            em_up = st.text_input("Work Email", key="su_e")
            pw_up = st.text_input("Create Password", type="password", key="su_p")
            if st.button("Start Free Trial (2 Free Sends) →", key="su_b", use_container_width=True):
                if nm_up and em_up and pw_up:
                    st.session_state.user = nm_up.title()
                    st.rerun()
                else:
                    st.error("Fill in all fields to create your account.")

def render_home(user):
    st.markdown(f'<div class="grad-banner"><h1>⚡ Welcome to LeadPulse AI, {user}</h1><p>Find real clients, skip the cold-search grind, and send tailored emails in one click.</p></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="feat-card"><h3>🎯 1. Save Your Profile Once</h3><p>Store your name, business, and offer in the left sidebar—LeadPulse remembers it across every campaign so you never repeat yourself.</p></div>', unsafe_allow_html=True)
    c2.markdown('<div class="feat-card"><h3>🔍 2. Authentic Leads Only</h3><p>Automatically filters out social pages and directories to bring you real company websites and verified decision-maker emails.</p></div>', unsafe_allow_html=True)
    c3.markdown('<div class="feat-card"><h3>✉️ 3. 1-Click Gmail & Follow-Ups</h3><p>Launch a pre-filled Gmail compose window with a custom 3-paragraph pitch—and generate polite follow-ups in one click.</p></div>', unsafe_allow_html=True)
    st.write("")
    if st.button("🚀 Start Generating Leads Now →", use_container_width=True):
        st.session_state.page = "Find Leads"
        st.rerun()