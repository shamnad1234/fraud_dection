import streamlit as st
import requests
import json
from datetime import datetime

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FraudGuard AI — Credit Card Fraud Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

API_URL = "http://127.0.0.1:8000"

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* Global reset */
* { font-family: 'Inter', sans-serif; }

/* Dark gradient background */
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    min-height: 100vh;
}

/* Hide default header */
header[data-testid="stHeader"] { background: transparent; }
.stDeployButton { display: none; }

/* Hero banner */
.hero {
    background: linear-gradient(135deg, rgba(99,102,241,0.15) 0%, rgba(139,92,246,0.15) 100%);
    border: 1px solid rgba(139,92,246,0.3);
    border-radius: 20px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    text-align: center;
    backdrop-filter: blur(10px);
}
.hero h1 {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(90deg, #818cf8, #c084fc, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 0.5rem 0;
}
.hero p {
    color: rgba(255,255,255,0.65);
    font-size: 1.05rem;
    margin: 0;
}

/* Cards */
.card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 1.5rem;
    backdrop-filter: blur(10px);
    margin-bottom: 1rem;
}
.card-title {
    color: rgba(255,255,255,0.9);
    font-size: 0.85rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* Result cards */
.result-fraud {
    background: linear-gradient(135deg, rgba(239,68,68,0.2) 0%, rgba(185,28,28,0.2) 100%);
    border: 1px solid rgba(239,68,68,0.5);
    border-radius: 20px;
    padding: 2rem;
    text-align: center;
    animation: pulseRed 2s infinite;
}
.result-legit {
    background: linear-gradient(135deg, rgba(16,185,129,0.2) 0%, rgba(5,150,105,0.2) 100%);
    border: 1px solid rgba(16,185,129,0.5);
    border-radius: 20px;
    padding: 2rem;
    text-align: center;
    animation: pulseGreen 2s infinite;
}
@keyframes pulseRed {
    0%, 100% { box-shadow: 0 0 0 0 rgba(239,68,68,0.2); }
    50% { box-shadow: 0 0 20px 4px rgba(239,68,68,0.3); }
}
@keyframes pulseGreen {
    0%, 100% { box-shadow: 0 0 0 0 rgba(16,185,129,0.2); }
    50% { box-shadow: 0 0 20px 4px rgba(16,185,129,0.3); }
}
.result-icon { font-size: 3.5rem; margin-bottom: 0.5rem; }
.result-label {
    font-size: 2rem;
    font-weight: 800;
    margin-bottom: 0.3rem;
}
.result-fraud .result-label { color: #f87171; }
.result-legit .result-label { color: #34d399; }
.result-sub { color: rgba(255,255,255,0.6); font-size: 0.9rem; }

/* Confidence bar */
.conf-bar-bg {
    background: rgba(255,255,255,0.1);
    border-radius: 999px;
    height: 10px;
    overflow: hidden;
    margin: 0.8rem 0;
}
.conf-bar-fill-fraud {
    background: linear-gradient(90deg, #ef4444, #dc2626);
    height: 100%;
    border-radius: 999px;
    transition: width 1s ease;
}
.conf-bar-fill-legit {
    background: linear-gradient(90deg, #10b981, #059669);
    height: 100%;
    border-radius: 999px;
    transition: width 1s ease;
}

/* Stat boxes */
.stat-box {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    text-align: center;
}
.stat-value {
    font-size: 1.6rem;
    font-weight: 700;
    color: #a78bfa;
}
.stat-label {
    font-size: 0.75rem;
    color: rgba(255,255,255,0.5);
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-top: 0.2rem;
}


div.stButton > button {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.75rem 2.5rem !important;
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    width: 100% !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 20px rgba(99,102,241,0.4) !important;
    letter-spacing: 0.03em !important;
}
div.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(99,102,241,0.6) !important;
}

/* Divider */
hr { border-color: rgba(255,255,255,0.1) !important; }

/* History table */
.history-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.6rem 1rem;
    border-radius: 10px;
    margin-bottom: 0.4rem;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    font-size: 0.85rem;
    color: rgba(255,255,255,0.75);
}
.badge-fraud {
    background: rgba(239,68,68,0.2);
    color: #f87171;
    padding: 0.2rem 0.7rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
}
.badge-legit {
    background: rgba(16,185,129,0.2);
    color: #34d399;
    padding: 0.2rem 0.7rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
}

/* Status dot */
.status-dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    margin-right: 6px;
    animation: blink 1.5s infinite;
}
.status-online { background: #34d399; }
.status-offline { background: #f87171; }
@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(15,12,41,0.95) !important;
    border-right: 1px solid rgba(255,255,255,0.08) !important;
}
</style>
""", unsafe_allow_html=True)

# ── Session state ──────────────────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []
if "total_predictions" not in st.session_state:
    st.session_state.total_predictions = 0
if "total_fraud" not in st.session_state:
    st.session_state.total_fraud = 0

# ── API health check ───────────────────────────────────────────────────────────
def check_api_health():
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        return r.status_code == 200 and r.json().get("model_loaded", False)
    except Exception:
        return False

api_online = check_api_health()

# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🛡️ FraudGuard AI</h1>
  <p>Real-time credit card fraud detection powered by Machine Learning</p>
</div>
""", unsafe_allow_html=True)

# ── API status bar ─────────────────────────────────────────────────────────────
dot_class = "status-online" if api_online else "status-offline"
status_text = "API Online · Model Ready" if api_online else "API Offline — Start the FastAPI server"
st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:flex-end;margin-bottom:1rem;">
  <span style="font-size:0.82rem;color:rgba(255,255,255,0.5);">
    <span class="status-dot {dot_class}"></span>{status_text}
  </span>
</div>
""", unsafe_allow_html=True)

# ── Stats row ──────────────────────────────────────────────────────────────────
col_s1, col_s2, col_s3, col_s4 = st.columns(4)
total = st.session_state.total_predictions
fraud_count = st.session_state.total_fraud
legit_count = total - fraud_count
fraud_rate = (fraud_count / total * 100) if total > 0 else 0

with col_s1:
    st.markdown(f'<div class="stat-box"><div class="stat-value">{total}</div><div class="stat-label">Total Checks</div></div>', unsafe_allow_html=True)
with col_s2:
    st.markdown(f'<div class="stat-box"><div class="stat-value" style="color:#34d399">{legit_count}</div><div class="stat-label">Legitimate</div></div>', unsafe_allow_html=True)
with col_s3:
    st.markdown(f'<div class="stat-box"><div class="stat-value" style="color:#f87171">{fraud_count}</div><div class="stat-label">Fraudulent</div></div>', unsafe_allow_html=True)
with col_s4:
    st.markdown(f'<div class="stat-box"><div class="stat-value">{fraud_rate:.1f}%</div><div class="stat-label">Fraud Rate</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Main layout ────────────────────────────────────────────────────────────────
left_col, right_col = st.columns([1.1, 0.9], gap="large")

with left_col:
    st.markdown('<div class="card-title">💳 Transaction Details</div>', unsafe_allow_html=True)

    # Row 1
    c1, c2 = st.columns(2)
    with c1:
        cc_num_str = st.text_input(
            "Credit Card Number",
            value="4532015112830366",
            help="16-digit card number",
        )
        try:
            cc_num = int(cc_num_str)
        except ValueError:
            cc_num = 4532015112830366
            
    with c2:
        amt = st.number_input(
            "Transaction Amount ($)",
            min_value=0.01,
            max_value=50000.0,
            value=149.62,
            step=0.01,
            format="%.2f",
            help="Amount in USD",
        )

    # Row 2
    c3, c4 = st.columns(2)
    with c3:
        category = st.selectbox(
            "Merchant Category",
            options=[
                "grocery_pos", "entertainment", "food_dining", "gas_transport",
                "health_fitness", "home", "kids_pets", "misc_net", "misc_pos",
                "personal_care", "shopping_net", "shopping_pos", "travel",
            ],
            format_func=lambda x: x.replace("_", " ").title(),
            index=0,
        )
    with c4:
        gender = st.radio(
            "Cardholder Gender",
            options=["M", "F"],
            format_func=lambda x: "Male 👨" if x == "M" else "Female 👩",
            horizontal=True,
        )

    # Row 3
    c5, c6 = st.columns(2)
    with c5:
        zip_code = st.number_input(
            "ZIP Code",
            min_value=10000,
            max_value=99999,
            value=28277,
            step=1,
        )
    with c6:
        states_list = [
            "AL","AK","AZ","AR","CA","CO","CT","DE","FL","GA",
            "HI","ID","IL","IN","IA","KS","KY","LA","ME","MD",
            "MA","MI","MN","MS","MO","MT","NE","NV","NH","NJ",
            "NM","NY","NC","ND","OH","OK","OR","PA","RI","SC",
            "SD","TN","TX","UT","VT","VA","WA","WV","WI","WY",
        ]
        state = st.selectbox("State", options=states_list, index=states_list.index("TX"))

    # Row 4
    minutes_trans = st.slider(
        "⏱️ Minutes Since Last Transaction",
        min_value=0.0,
        max_value=120.0,
        value=25.0,
        step=0.5,
        help="Time elapsed since the previous transaction on this card",
    )

    st.markdown("<br>", unsafe_allow_html=True)
    predict_btn = st.button("🔍 Analyze Transaction", use_container_width=True)

# ── Right column: Results ──────────────────────────────────────────────────────
with right_col:
    st.markdown('<div class="card-title">📊 Analysis Result</div>', unsafe_allow_html=True)

    if predict_btn:
        if not api_online:
            st.error("⚠️ Cannot reach FastAPI backend. Please start the server first:\n\n`uvicorn backend.main:app --reload`")
        else:
            payload = {
                "cc_num": int(cc_num),
                "category": category,
                "amt": float(amt),
                "gender": gender,
                "zip": int(zip_code),
                "states": state,
                "minutes_trans": float(minutes_trans),
            }
            with st.spinner("Analyzing transaction..."):
                try:
                    resp = requests.post(f"{API_URL}/predict", json=payload, timeout=10)
                    resp.raise_for_status()
                    result = resp.json()

                    is_fraud = result["is_fraud"]
                    label = result["label"]
                    confidence = result["confidence"]
                    fraud_prob = result["fraud_probability"]

                    # Update session stats
                    st.session_state.total_predictions += 1
                    if is_fraud:
                        st.session_state.total_fraud += 1

                    # Add to history
                    st.session_state.history.insert(0, {
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "amt": amt,
                        "category": category.replace("_", " ").title(),
                        "label": label,
                        "is_fraud": is_fraud,
                        "confidence": confidence,
                    })
                    st.session_state.history = st.session_state.history[:10]

                    # Result card
                    if is_fraud:
                        st.markdown(f"""
                        <div class="result-fraud">
                          <div class="result-icon">🚨</div>
                          <div class="result-label">FRAUDULENT</div>
                          <div class="result-sub">This transaction appears suspicious</div>
                          <div class="conf-bar-bg">
                            <div class="conf-bar-fill-fraud" style="width:{fraud_prob*100:.1f}%"></div>
                          </div>
                          <div style="color:#f87171;font-weight:700;font-size:1.3rem;">{fraud_prob*100:.1f}% Fraud Probability</div>
                          <div style="color:rgba(255,255,255,0.4);font-size:0.8rem;margin-top:0.3rem;">Model confidence: {confidence*100:.1f}%</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="result-legit">
                          <div class="result-icon">✅</div>
                          <div class="result-label">LEGITIMATE</div>
                          <div class="result-sub">This transaction looks safe</div>
                          <div class="conf-bar-bg">
                            <div class="conf-bar-fill-legit" style="width:{(1-fraud_prob)*100:.1f}%"></div>
                          </div>
                          <div style="color:#34d399;font-weight:700;font-size:1.3rem;">{(1-fraud_prob)*100:.1f}% Safe Score</div>
                          <div style="color:rgba(255,255,255,0.4);font-size:0.8rem;margin-top:0.3rem;">Model confidence: {confidence*100:.1f}%</div>
                        </div>
                        """, unsafe_allow_html=True)

                    # Transaction summary
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div class="card-title">📋 Transaction Summary</div>', unsafe_allow_html=True)

                    summary_data = {
                        "Field": ["Amount", "Category", "Gender", "ZIP", "State", "Mins Since Last Txn"],
                        "Value": [
                            f"${amt:,.2f}",
                            category.replace("_", " ").title(),
                            "Male" if gender == "M" else "Female",
                            str(zip_code),
                            state,
                            f"{minutes_trans:.1f} min",
                        ]
                    }
                    import pandas as pd
                    df = pd.DataFrame(summary_data)
                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Field": st.column_config.TextColumn(width="medium"),
                            "Value": st.column_config.TextColumn(width="medium"),
                        }
                    )

                    # Rerun to refresh stats
                    st.rerun()

                except requests.exceptions.RequestException as e:
                    st.error(f"❌ API Error: {str(e)}")

    else:
        # Placeholder
        st.markdown("""
        <div style="
            border: 2px dashed rgba(255,255,255,0.15);
            border-radius: 20px;
            padding: 3rem 2rem;
            text-align: center;
            color: rgba(255,255,255,0.3);
        ">
            <div style="font-size:3rem;margin-bottom:1rem;">🔍</div>
            <div style="font-size:1rem;font-weight:500;">Fill in the transaction details on the left and click <strong style="color:rgba(255,255,255,0.5);">Analyze Transaction</strong></div>
            <div style="font-size:0.82rem;margin-top:0.5rem;">Our AI model will instantly classify the transaction</div>
        </div>
        """, unsafe_allow_html=True)

# ── Recent History ─────────────────────────────────────────────────────────────
if st.session_state.history:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="card-title">🕑 Recent Predictions</div>', unsafe_allow_html=True)

    history_html = ""
    for h in st.session_state.history:
        badge = f'<span class="badge-fraud">FRAUD</span>' if h["is_fraud"] else f'<span class="badge-legit">LEGIT</span>'
        history_html += f"""
        <div class="history-row">
            <span>🕐 {h['time']}</span>
            <span>${h['amt']:,.2f}</span>
            <span>{h['category']}</span>
            <span>{badge}</span>
            <span style="color:rgba(255,255,255,0.4);">{h['confidence']*100:.0f}% conf</span>
        </div>
        """
    st.markdown(history_html, unsafe_allow_html=True)

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center;color:rgba(255,255,255,0.2);font-size:0.8rem;">
    FraudGuard AI · Decision Tree Classifier · Built with FastAPI + Streamlit
</div>
""", unsafe_allow_html=True)
