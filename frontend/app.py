import streamlit as st
import sys
import os
import threading

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="PrivacyAudit AI",
    page_icon="🔐",
    layout="centered"
)

# ── Cache the embedding model ─────────────────────────────────
# This loads the model ONCE and reuses it
# Instead of reloading every single time
@st.cache_resource
def load_embeddings():
    from rag.embeddings import get_embeddings
    return get_embeddings()

# ── Cache the orchestrator ────────────────────────────────────
@st.cache_resource
def load_orchestrator():
    from agents.orchestrator import run_privacy_audit
    return run_privacy_audit

# ── Header ────────────────────────────────────────────────────
st.title("🔐 PrivacyAudit AI")
st.subheader("Find out how exposed your personal data is online")
st.markdown("---")

# ── Input form ────────────────────────────────────────────────
st.markdown("### Enter Your Details")
st.info("Your data is never stored. It is only used for the scan.")

name  = st.text_input("Full Name", placeholder="Enter Your Name here")
email = st.text_input("Email Address", placeholder="Enter your Email here")
city  = st.text_input("City (optional)", placeholder="Enter your city here")
phone = st.text_input("Phone Number (optional)", placeholder="98XXXXXXXX")

st.markdown("---")

# ── Run button ────────────────────────────────────────────────
if st.button("🔍 Start Privacy Audit", use_container_width=True):

    if not name or not email:
        st.error("Please enter your name and email to continue.")
    else:
        # ── Step by step progress ─────────────────────────────
        st.markdown("### Scanning...")

        step1 = st.empty()
        step2 = st.empty()
        step3 = st.empty()
        step4 = st.empty()
        step5 = st.empty()
        progress = st.progress(0)

        try:
            # Import agents
            from agents.dark_web_agent import check_email_breach
            from agents.broker_agent import check_data_brokers
            from agents.social_agent import check_social_footprint
            from agents.risk_scorer import calculate_privacy_score
            from agents.cleanup_agent import generate_cleanup_plan

            # ── Run agents with live updates ──────────────────

            # Agent 1
            step1.info("🔍 Step 1/5 — Checking dark web breaches...")
            breach_result = check_email_breach(email)
            step1.success(
                f"✅ Step 1/5 — Breaches found: "
                f"{breach_result['breaches_found']}"
            )
            progress.progress(20)

            # Agent 2
            step2.info("🔍 Step 2/5 — Searching public listings...")
            broker_result = check_data_brokers(name, phone, city)
            step2.success(
                f"✅ Step 2/5 — Public listings found: "
                f"{broker_result['total_listings']}"
            )
            progress.progress(40)

            # Agent 3
            step3.info("🔍 Step 3/5 — Checking social footprint...")
            social_result = check_social_footprint(name, email, city)
            step3.success(
                f"✅ Step 3/5 — Profiles found: "
                f"{social_result['total_profiles']}"
            )
            progress.progress(60)

            # Agent 4
            step4.info("🔍 Step 4/5 — Calculating privacy score...")
            score_result = calculate_privacy_score(
                breach_result,
                broker_result,
                social_result
            )
            step4.success(
                f"✅ Step 4/5 — Privacy Score: "
                f"{score_result['privacy_score']}/100"
            )
            progress.progress(80)

            # Agent 5
            step5.info("🔍 Step 5/5 — Generating cleanup plan...")
            cleanup_result = generate_cleanup_plan(
                breach_result,
                broker_result,
                social_result,
                score_result
            )
            step5.success("✅ Step 5/5 — Cleanup plan ready!")
            progress.progress(100)

            st.markdown("---")

            # ── Privacy Score ─────────────────────────────────
            score   = score_result["privacy_score"]
            grade   = score_result["grade"]
            summary = score_result["summary"]

            st.markdown("### Your Privacy Score")

            if score >= 80:
                color = "green"
            elif score >= 60:
                color = "orange"
            else:
                color = "red"

            st.markdown(
                f"<h1 style='text-align:center; color:{color};'>"
                f"{score} / 100 — {grade}"
                f"</h1>",
                unsafe_allow_html=True
            )

            st.progress(score / 100)
            st.info(summary)
            st.markdown("---")

            # ── Score Breakdown ───────────────────────────────
            st.markdown("### Score Breakdown")
            col1, col2, col3 = st.columns(3)

            with col1:
                breach_count = breach_result["breaches_found"]
                st.metric(
                    label="Data Breaches",
                    value=breach_count,
                    delta="Found" if breach_count > 0 else "Clean"
                )

            with col2:
                listing_count = broker_result["total_listings"]
                st.metric(
                    label="Public Listings",
                    value=listing_count,
                    delta="Found" if listing_count > 0 else "Clean"
                )

            with col3:
                profile_count = social_result["total_profiles"]
                st.metric(
                    label="Social Profiles",
                    value=profile_count,
                    delta="Found" if profile_count > 0 else "Clean"
                )

            st.markdown("---")

            # ── Breach Details ────────────────────────────────
            if breach_result["breaches_found"] > 0:
                st.markdown("### ⚠️ Breaches Found")
                for breach in breach_result["breaches"]:
                    st.error(f"**{breach['name']}** — {breach['date']}")

            # ── Broker Details ────────────────────────────────
            if broker_result["total_listings"] > 0:
                st.markdown("### 📋 Public Listings Found")
                for f in broker_result["findings"][:5]:
                    st.warning(
                        f"**[{f['risk']}]** {f['title']}\n\n"
                        f"{f['url']}"
                    )

            # ── Social Details ────────────────────────────────
            if social_result["total_profiles"] > 0:
                st.markdown("### 👤 Social Profiles Found")
                for f in social_result["findings"][:5]:
                    st.warning(
                        f"**[{f['risk']}]** {f['platform']} "
                        f"— {f['title']}"
                    )

            st.markdown("---")

            # ── Cleanup Plan ──────────────────────────────────
            st.markdown("### 🧹 Your Personalised Cleanup Plan")
            st.markdown(cleanup_result["cleanup_plan"])

            st.markdown("---")
            st.success(
                "Scan complete! Follow the cleanup plan above "
                "to improve your privacy score."
            )

        except Exception as e:
            st.error(f"Something went wrong: {e}")
            progress.progress(0)
