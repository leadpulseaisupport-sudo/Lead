import streamlit as st

def apply_theme():
    st.markdown("""<style>
    .stApp{background:linear-gradient(135deg,#041017 0%,#08262c 50%,#051b24 100%);color:#f0fdf4}
    .grad-banner{background:linear-gradient(120deg,#059669 0%,#0284c7 55%,#d97706 100%);padding:2rem;border-radius:18px;margin-bottom:1.2rem;box-shadow:0 10px 28px rgba(2,132,199,.3)}
    .grad-banner h1,.grad-banner p{color:#fff;margin:0}.grad-banner p{margin-top:.4rem;opacity:.95}
    .plan-ind{background:linear-gradient(160deg,#082f49,#061826);border:2px solid #06b6d4;border-radius:14px;padding:1.2rem}
    .plan-biz{background:linear-gradient(160deg,#064e3b,#042f2e);border:2px solid #f59e0b;border-radius:14px;padding:1.2rem}
    div.stButton>button{background:linear-gradient(90deg,#10b981,#0284c7);color:#fff;border:none;border-radius:10px;font-weight:700}
    </style>""", unsafe_allow_html=True)

@st.dialog("🚀 Free Leads Used — Upgrade to Continue", width="large")
def pay_popup(rzp_ind, rzp_biz):
    st.caption("Complete payment via Razorpay / UPI, then click Activate below to unlock unlimited leads & Daily Updates.")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="plan-ind"><span style="background:#06b6d4;color:#041017;padding:2px 9px;border-radius:12px;font-weight:800;font-size:.75rem">INDIVIDUAL PLAN</span><h3 style="color:#fff;margin-top:.5rem">Solo Creator & Freelancer</h3><h2 style="color:#38bdf8">₹1,500 <span style="font-size:.9rem;color:#94a3b8">/ month</span></h2><ul style="color:#e0f2fe;font-size:.88rem"><li><b>300 Verified Leads</b> & website scans / mo</li><li><b>Daily Email Updates</b> (5 fresh leads/day)</li><li><b>1 Connected Gmail</b> sending inbox</li><li><b>Claude AI</b> custom pitch writer + CSV export</li></ul></div>', unsafe_allow_html=True)
        st.link_button("💳 Pay ₹1,500 via Razorpay / UPI →", rzp_ind, use_container_width=True)
        if st.button("✅ I Paid ₹1,500 — Activate Individual", key="bi", use_container_width=True):
            st.session_state.plan = "Individual Plan (₹1,500/mo)"
            st.rerun()
    with c2:
        st.markdown('<div class="plan-biz"><span style="background:#f59e0b;color:#041017;padding:2px 9px;border-radius:12px;font-weight:800;font-size:.75rem">BUSINESS PLAN</span><h3 style="color:#fff;margin-top:.5rem">Growth Team & Enterprise</h3><h2 style="color:#fbbf24">₹29,999 <span style="font-size:.9rem;color:#a7f3d0">/ month</span></h2><ul style="color:#ecfdf5;font-size:.88rem"><li><b>Unlimited Verified Leads</b> & deep site crawling</li><li><b>Daily Priority Digest</b> (up to 25 leads/day)</li><li><b>Up to 10 Team Seats</b> & multi-inbox routing</li><li><b>Custom Brand Voice</b> + Priority WhatsApp support</li></ul></div>', unsafe_allow_html=True)
        st.link_button("💳 Pay ₹29,999 via Razorpay / UPI →", rzp_biz, use_container_width=True)
        if st.button("✅ I Paid ₹29,999 — Activate Business", key="bc", use_container_width=True):
            st.session_state.plan = "Business Plan (₹29,999/mo)"
            st.rerun()

def render_login():
    st.markdown('<div class="grad-banner"><h1>⚡ LeadPulse AI</h1><p>Discover verified company websites, extract decision-maker emails, and launch personalized outreach in seconds.</p></div>', unsafe_allow_html=True)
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
