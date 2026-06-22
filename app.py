import streamlit as st
import pandas as pd
import pickle

# ============================================================================
# PAGE CONFIG
# ============================================================================
st.set_page_config(page_title="CrediGuard // Underwriting Desk", page_icon="◈", layout="wide")

# ============================================================================
# DESIGN SYSTEM
# Aesthetic: an underwriter's instrument panel, not a generic SaaS dashboard.
# Numbers read like a ledger (mono face); labels read like a clean form (grotesk).
# One accent color (amber/gold = creditworthiness, vaults, ledgers) used sparingly.
# The signature element is a radial risk gauge with a needle and a threshold tick,
# replacing the static "colored box" verdict pattern.
# ============================================================================
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">

<style>
:root{
    --bg:        #0B0F14;
    --panel:     #12171F;
    --panel-2:   #161C26;
    --line:      #232B36;
    --ink:       #E8EBF0;
    --ink-dim:   #8B94A7;
    --ink-faint: #5A6374;
    --gold:      #E0A82E;
    --gold-dim:  #8a6c24;
    --green:     #3FBF8F;
    --green-dim: #1c4a3a;
    --red:       #F2545B;
    --red-dim:   #5a2329;
}

html, body, .stApp { background-color: var(--bg) !important; }
* { font-family: 'Inter', sans-serif; }

[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.2rem; max-width: 1280px; }
#MainMenu, footer { visibility: hidden; }

/* ---------------- Masthead ---------------- */
.cg-mast {
    display: flex; align-items: baseline; justify-content: space-between;
    border-bottom: 1px solid var(--line); padding-bottom: 18px; margin-bottom: 28px;
}
.cg-mast-left { display:flex; align-items:baseline; gap: 14px; }
.cg-mark {
    font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: var(--gold);
    border: 1.5px solid var(--gold-dim); border-radius: 6px; padding: 2px 8px; line-height: 1;
}
.cg-title { font-size: 22px; font-weight: 800; color: var(--ink); letter-spacing: -0.01em; }
.cg-title span { color: var(--gold); font-weight: 400; font-style: italic; }
.cg-sub {
    font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: var(--ink-faint);
    text-transform: uppercase; letter-spacing: 0.08em;
}
.cg-session {
    font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: var(--ink-dim);
    text-align: right; line-height: 1.6;
}
.cg-session b { color: var(--ink); }

/* ---------------- Section ledger numbering ---------------- */
.cg-section-head {
    display:flex; align-items:center; gap: 10px; margin: 0 0 14px 0;
}
.cg-section-num {
    font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: var(--gold);
    border: 1px solid var(--gold-dim); border-radius: 4px; width: 24px; height: 24px;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.cg-section-title {
    font-size: 13px; font-weight: 600; color: var(--ink); text-transform: uppercase;
    letter-spacing: 0.06em;
}
.cg-section-rule { flex: 1; height: 1px; background: var(--line); }

/* ---------------- Panel card ----------------
   These are real st.container(border=True, key=...) elements.
   Streamlit attaches the `.st-key-<key>` class directly to the
   container element, so we restyle that element's own border/background
   rather than hand-rolled <div> tags (which never actually nested the
   Streamlit widgets inside them — that was the source of the stray
   empty boxes in the previous version). */
.st-key-applicant_panel, .st-key-output_panel {
    background-color: var(--panel) !important;
    border: 1px solid var(--line) !important;
    border-radius: 10px !important;
    padding: 26px 28px !important;
}
.st-key-output_panel { min-height: 560px; }

/* ---------------- Form field typography ---------------- */
label, .stSelectbox label, .stNumberInput label {
    color: var(--ink-dim) !important; font-size: 12.5px !important; font-weight: 500 !important;
    text-transform: uppercase; letter-spacing: 0.03em;
}
div[data-baseweb="select"] > div, .stNumberInput input {
    background-color: var(--panel-2) !important; color: var(--ink) !important;
    border: 1px solid var(--line) !important; border-radius: 7px !important;
    font-family: 'IBM Plex Mono', monospace !important; font-size: 14px !important;
}
div[data-baseweb="select"] > div:focus-within, .stNumberInput input:focus {
    border-color: var(--gold-dim) !important; box-shadow: 0 0 0 1px var(--gold-dim) !important;
}
.stNumberInput button { background-color: var(--panel-2) !important; border-color: var(--line) !important; }
ul[role="listbox"] { background-color: var(--panel-2) !important; border: 1px solid var(--line) !important; }
li[role="option"] { color: var(--ink) !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 13.5px; }
li[role="option"]:hover { background-color: var(--gold-dim) !important; }

hr { border-color: var(--line) !important; margin: 22px 0 !important; }

/* ---------------- Submit button ---------------- */
div.stButton > button:first-child {
    background-color: var(--gold); color: #14110a; border: none; border-radius: 7px;
    padding: 13px 20px; font-weight: 700; font-size: 13.5px; width: 100%;
    text-transform: uppercase; letter-spacing: 0.05em; transition: 0.15s ease;
}
div.stButton > button:first-child:hover {
    background-color: #f0bb46; transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(224,168,46,0.25);
}
div.stButton > button:first-child:active { transform: translateY(0); }

/* ---------------- Verdict ribbon ---------------- */
.cg-verdict {
    border-radius: 9px; padding: 16px 20px; display:flex; align-items:center; gap:14px;
    margin-bottom: 22px;
}
.cg-verdict.approve { background: var(--green-dim); border: 1px solid #2f7a5e; }
.cg-verdict.decline { background: var(--red-dim); border: 1px solid #9c3a41; }
.cg-verdict-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink:0; }
.cg-verdict.approve .cg-verdict-dot { background: var(--green); box-shadow: 0 0 8px var(--green); }
.cg-verdict.decline .cg-verdict-dot { background: var(--red); box-shadow: 0 0 8px var(--red); }
.cg-verdict-text b { font-size: 15px; letter-spacing: 0.02em; }
.cg-verdict.approve .cg-verdict-text b { color: #b9f0d8; }
.cg-verdict.decline .cg-verdict-text b { color: #fbc4c8; }
.cg-verdict-text span { display:block; font-size: 12px; color: var(--ink-dim); margin-top: 2px; }

/* ---------------- Ledger rows (breakdown) ---------------- */
.cg-ledger { border-top: 1px solid var(--line); margin-top: 18px; }
.cg-ledger-row {
    display:flex; justify-content: space-between; align-items: baseline;
    padding: 11px 0; border-bottom: 1px dashed var(--line);
}
.cg-ledger-label { font-size: 12.5px; color: var(--ink-dim); }
.cg-ledger-value {
    font-family: 'IBM Plex Mono', monospace; font-size: 13.5px; color: var(--ink); font-weight: 500;
}

/* ---------------- Empty state ---------------- */
.cg-empty {
    text-align:center; padding: 70px 20px; color: var(--ink-faint);
}
.cg-empty-mark {
    font-family: 'IBM Plex Mono', monospace; font-size: 34px; color: var(--gold-dim);
    border: 1.5px dashed var(--line); border-radius: 50%; width: 64px; height: 64px;
    display:flex; align-items:center; justify-content:center; margin: 0 auto 18px;
}
.cg-empty-title { font-size: 14px; font-weight: 600; color: var(--ink-dim); letter-spacing: 0.02em; }
.cg-empty-sub { font-size: 12.5px; color: var(--ink-faint); margin-top: 6px; max-width: 280px; margin-left:auto; margin-right:auto; }

[data-testid="stMetricValue"] { font-family: 'IBM Plex Mono', monospace; }

@media (max-width: 800px){
    .cg-mast { flex-direction: column; gap: 10px; }
    .cg-session { text-align: left; }
}
</style>
""", unsafe_allow_html=True)


# ============================================================================
# DATA / MODEL LOADING  (unchanged logic — only the surrounding UI changed)
# ============================================================================
@st.cache_resource
def load_assets():
    with open("loan_xgb_model.pkl", "rb") as f:
        model = pickle.load(f)
    with open("loan_scaler.pkl", "rb") as f:
        scaler = pickle.load(f)
    with open("loan_le_dict.pkl", "rb") as f:
        le_dict = pickle.load(f)
    with open("loan_feature_order.pkl", "rb") as f:
        feature_order = pickle.load(f)

    df_raw = pd.read_json("loan_approval_dataset.json")
    state_city_map = df_raw.groupby("STATE")["CITY"].apply(lambda x: sorted(list(set(x)))).to_dict()

    return model, scaler, le_dict, feature_order, state_city_map

try:
    model, scaler, le_dict, feature_order, state_city_map = load_assets()
except Exception as e:
    st.error("Error loading deployment assets. Verify that your .pkl files and 'loan_approval_dataset.json' are all in this directory!")
    st.stop()


def clean_label(text):
    return str(text).replace("_", " ").title()


# ============================================================================
# RISK GAUGE — the signature element.
# Semicircular dial, needle sweep, threshold tick mark, rendered as inline SVG.
# ============================================================================
def render_gauge(probability: float, threshold: float) -> str:
    import math

    pct = max(0.0, min(1.0, probability))
    cx, cy, r = 150, 150, 110

    def point_on_arc(p):
        angle = math.pi - (p * math.pi)  # 180° (left) -> 0° (right)
        x = cx + r * math.cos(angle)
        y = cy - r * math.sin(angle)
        return x, y

    # background arc track (180 -> 0 degrees, drawn as a single path)
    start_x, start_y = point_on_arc(0.0)
    end_x, end_y = point_on_arc(1.0)

    # colored progress arc up to current probability
    prog_x, prog_y = point_on_arc(pct)
    large_arc = 1 if pct > 0.5 else 0

    needle_angle = math.pi - (pct * math.pi)
    needle_len = r - 22
    needle_x = cx + needle_len * math.cos(needle_angle)
    needle_y = cy - needle_len * math.sin(needle_angle)

    # threshold tick
    th_angle = math.pi - (threshold * math.pi)
    tick_inner_r = r - 16
    tick_outer_r = r + 10
    tix1 = cx + tick_inner_r * math.cos(th_angle)
    tiy1 = cy - tick_inner_r * math.sin(th_angle)
    tix2 = cx + tick_outer_r * math.cos(th_angle)
    tiy2 = cy - tick_outer_r * math.sin(th_angle)

    arc_color = "#F2545B" if pct > threshold else "#3FBF8F"

    svg = f'''
    <svg viewBox="0 0 300 215" xmlns="http://www.w3.org/2000/svg" style="width:100%; max-width:320px; display:block; margin:0 auto;">
        <path d="M {start_x:.1f} {start_y:.1f} A {r} {r} 0 0 1 {end_x:.1f} {end_y:.1f}"
              fill="none" stroke="#232B36" stroke-width="14" stroke-linecap="round" />
        <path d="M {start_x:.1f} {start_y:.1f} A {r} {r} 0 {large_arc} 1 {prog_x:.1f} {prog_y:.1f}"
              fill="none" stroke="{arc_color}" stroke-width="14" stroke-linecap="round" opacity="0.9" />
        <line x1="{tix1:.1f}" y1="{tiy1:.1f}" x2="{tix2:.1f}" y2="{tiy2:.1f}"
              stroke="#E0A82E" stroke-width="2.5" stroke-dasharray="2,2" />
        <text x="{tix2:.1f}" y="{tiy2 - 6:.1f}" fill="#E0A82E" font-family="IBM Plex Mono, monospace"
              font-size="9" text-anchor="middle">CUTOFF</text>
        <circle cx="{cx}" cy="{cy}" r="6" fill="#E8EBF0" />
        <line x1="{cx}" y1="{cy}" x2="{needle_x:.1f}" y2="{needle_y:.1f}"
              stroke="#E8EBF0" stroke-width="3" stroke-linecap="round" />
        <text x="{cx}" y="{cy + 38}" fill="#E8EBF0" font-family="IBM Plex Mono, monospace"
              font-size="30" font-weight="600" text-anchor="middle">{pct*100:.1f}%</text>
        <text x="{cx}" y="{cy + 58}" fill="#5A6374" font-family="Inter, sans-serif"
              font-size="11" text-anchor="middle" letter-spacing="1">DEFAULT PROBABILITY</text>
    </svg>
    '''
    return svg


# ============================================================================
# MASTHEAD
# ============================================================================
import datetime
st.markdown(f"""
<div class="cg-mast">
    <div class="cg-mast-left">
        <div class="cg-mark">◈</div>
        <div>
            <div class="cg-title">CrediGuard <span>underwriting desk</span></div>
            <div class="cg-sub">Gradient-boosted credit risk engine</div>
        </div>
    </div>
    <div class="cg-session">
        SESSION &nbsp;<b>{datetime.datetime.now().strftime('%d %b %Y, %H:%M')}</b><br>
        ENGINE &nbsp;<b>XGBoost v.deployed</b>
    </div>
</div>
""", unsafe_allow_html=True)

left_col, right_col = st.columns([5, 3], gap="large")

# ============================================================================
# LEFT — APPLICANT LEDGER (sequential intake, numbered because order is
# genuinely how an underwriter would work through a file: money, person, place)
# ============================================================================
with left_col:
    panel = st.container(border=True, key="applicant_panel")
    with panel:
        st.markdown("""
        <div class="cg-section-head">
            <div class="cg-section-num">1</div>
            <div class="cg-section-title">Financial &amp; Professional Standing</div>
            <div class="cg-section-rule"></div>
        </div>
        """, unsafe_allow_html=True)
        sub_col1, sub_col2 = st.columns(2)
        with sub_col1:
            income = st.number_input("Annual Income (₹)", min_value=0, value=600000, step=25000)
            profession = st.selectbox("Profession", options=list(le_dict["Profession"].classes_), format_func=clean_label)
        with sub_col2:
            experience = st.number_input("Total Work Experience (yrs)", min_value=0, max_value=50, value=5)
            current_job_yrs = st.number_input("Tenure in Current Job (yrs)", min_value=0, max_value=50, value=3)

        st.markdown("""
        <div class="cg-section-head" style="margin-top:8px;">
            <div class="cg-section-num">2</div>
            <div class="cg-section-title">Demographics &amp; Assets</div>
            <div class="cg-section-rule"></div>
        </div>
        """, unsafe_allow_html=True)
        sub_col3, sub_col4 = st.columns(2)
        with sub_col3:
            age = st.number_input("Applicant Age", min_value=18, max_value=100, value=30)
            married_single = st.selectbox("Marital Status", options=["Single", "Married"])
            car_ownership = st.selectbox("Owns a Vehicle?", options=["No", "Yes"])
        with sub_col4:
            house_ownership = st.selectbox("House Ownership Status", options=list(le_dict["House_Ownership"].classes_), format_func=clean_label)
            current_house_yrs = st.number_input("Years in Current House", min_value=0, max_value=30, value=5)

        st.markdown("""
        <div class="cg-section-head" style="margin-top:8px;">
            <div class="cg-section-num">3</div>
            <div class="cg-section-title">Location</div>
            <div class="cg-section-rule"></div>
        </div>
        """, unsafe_allow_html=True)
        sub_col5, sub_col6 = st.columns(2)
        with sub_col5:
            available_states = sorted(list(state_city_map.keys()))
            selected_state = st.selectbox("State", options=available_states, format_func=clean_label)
        with sub_col6:
            available_cities = state_city_map.get(selected_state, [])
            selected_city = st.selectbox("City / District", options=available_cities, format_func=clean_label)

        st.markdown("<br>", unsafe_allow_html=True)
        evaluate_btn = st.button("Run Risk Assessment →")


# ============================================================================
# RIGHT — VERDICT + GAUGE + LEDGER BREAKDOWN
# ============================================================================
with right_col:
    panel = st.container(border=True, key="output_panel")
    with panel:
        st.markdown("""
        <div class="cg-section-head">
            <div class="cg-section-num">◈</div>
            <div class="cg-section-title">Assessment Output</div>
            <div class="cg-section-rule"></div>
        </div>
        """, unsafe_allow_html=True)

        if evaluate_btn:
            raw_payload = {
                'Income': [income],
                'Age': [age],
                'Experience': [experience],
                'Married/Single': [1 if married_single == "Single" else 0],
                'House_Ownership': [house_ownership],
                'Car_Ownership': [1 if car_ownership == "Yes" else 0],
                'Profession': [profession],
                'CITY': [selected_city],
                'STATE': [selected_state],
                'CURRENT_JOB_YRS': [current_job_yrs],
                'CURRENT_HOUSE_YRS': [current_house_yrs]
            }
            input_df = pd.DataFrame(raw_payload)

            for col in ["House_Ownership", "Profession", "STATE", "CITY"]:
                input_df[col] = le_dict[col].transform(input_df[col])

            input_df = input_df[feature_order]
            input_df_scaled = scaler.transform(input_df)

            risk_probability = model.predict_proba(input_df_scaled)[0][1]
            threshold = 0.30
            declined = risk_probability > threshold

            verdict_class = "decline" if declined else "approve"
            verdict_label = "NOT ELIGIBLE" if declined else "APPROVED"
            verdict_sub = "Exceeds target default threshold." if declined else "Clear for processing."

            st.markdown(f"""
            <div class="cg-verdict {verdict_class}">
                <div class="cg-verdict-dot"></div>
                <div class="cg-verdict-text">
                    <b>{verdict_label}</b>
                    <span>{verdict_sub}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(render_gauge(risk_probability, threshold), unsafe_allow_html=True)

            income_age_ratio = int(income / age) if age else 0
            st.markdown(f"""
            <div class="cg-ledger">
                <div class="cg-ledger-row">
                    <span class="cg-ledger-label">Income-to-age ratio</span>
                    <span class="cg-ledger-value">₹{income_age_ratio:,}</span>
                </div>
                <div class="cg-ledger-row">
                    <span class="cg-ledger-label">Job tenure / residency</span>
                    <span class="cg-ledger-value">{current_job_yrs}y / {current_house_yrs}y</span>
                </div>
                <div class="cg-ledger-row">
                    <span class="cg-ledger-label">Applicant</span>
                    <span class="cg-ledger-value">{clean_label(profession)}, {age}</span>
                </div>
                <div class="cg-ledger-row" style="border-bottom:none;">
                    <span class="cg-ledger-label">Decision engine</span>
                    <span class="cg-ledger-value">XGBoost · cutoff {threshold:.0%}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="cg-empty">
                <div class="cg-empty-mark">◈</div>
                <div class="cg-empty-title">Awaiting evaluation</div>
                <div class="cg-empty-sub">Complete the applicant ledger on the left and run the assessment to see the risk gauge.</div>
            </div>
            """, unsafe_allow_html=True)