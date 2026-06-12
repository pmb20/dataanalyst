import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import utils

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Finance Insights Portfolio",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── GLOBAL CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

  html, body,
  [data-testid="stAppViewContainer"],
  [data-testid="stMain"], .main {
    font-family: 'Outfit', sans-serif !important;
    background-color: #0B0F19 !important;
    color: #F8FAFC !important;
  }
  [data-testid="stHeader"]  { background-color: #0B0F19 !important; border-bottom: 1px solid #1E293B; }
  [data-testid="stToolbar"] { display: none !important; }

  /* ── Widgets ── */
  div[data-baseweb="select"] > div {
    background-color: #1A2740 !important; border: 1px solid #2D4060 !important;
    color: #F8FAFC !important; border-radius: 8px !important; font-family: 'Outfit', sans-serif !important;
  }
  div[data-baseweb="select"] * { color: #F8FAFC !important; }
  div[data-baseweb="select"] li:hover { background-color: #243550 !important; }
  .stTextInput input, .stDateInput input {
    background-color: #1A2740 !important; color: #F8FAFC !important;
    border: 1px solid #2D4060 !important; border-radius: 8px !important;
    font-family: 'Outfit', sans-serif !important;
  }
  div[data-testid="stMultiSelect"] div[data-baseweb="tag"] {
    background-color: rgba(56,189,248,0.15) !important; border: 1px solid rgba(56,189,248,0.3) !important;
    color: #38BDF8 !important; border-radius: 4px !important;
  }

  /* ── Layout ── */
  .block-container {
    padding-top: 1.5rem !important; padding-bottom: 2rem !important;
    padding-left: 2.5rem !important; padding-right: 2.5rem !important;
    max-width: 100% !important;
  }

  /* ── Chart Cards ── */
  div[data-testid="stVerticalBlockBorder"] {
    background-color: #141D2F !important; border: 1px solid #1E2D45 !important;
    border-radius: 14px !important; box-shadow: 0 2px 12px rgba(0,0,0,0.25) !important;
    padding: 20px !important; margin-bottom: 0.75rem !important;
    transition: border-color 0.2s ease;
  }
  div[data-testid="stVerticalBlockBorder"]:hover { border-color: #2D4060 !important; }

  /* ── Expander ── */
  details[data-testid="stExpander"] {
    background-color: #141D2F !important; border: 1px solid #1E2D45 !important; border-radius: 10px !important;
  }
  details summary { color: #94A3B8 !important; font-weight: 600 !important; font-family: 'Outfit', sans-serif !important; }

  /* ── Divider line ── */
  .chart-row-divider { border: none; border-top: 1px solid #1E2D45; margin: 18px 0; }

  /* ── Section headings ── */
  .section-title {
    font-size: 14px; font-weight: 700; color: #94A3B8;
    text-transform: uppercase; letter-spacing: 1px;
    margin: 0 0 14px 0; padding-bottom: 8px; border-bottom: 1px solid #1E2D45;
  }

  /* ── Dashboard header ── */
  .dash-title { font-size: 26px; font-weight: 800; color: #F8FAFC; letter-spacing: -0.5px; line-height: 1; }
  .dash-subtitle { font-size: 12px; color: #475569; margin-top: 6px; text-transform: uppercase; letter-spacing: 1.2px; font-weight: 500; }
  .dash-badge { font-size: 11px; text-transform: uppercase; color: #64748B; font-weight: 600; letter-spacing: 0.5px; }
  .dash-period { font-size: 14px; font-weight: 700; color: #38BDF8; margin-top: 3px; }

  /* ── Active filter pill ── */
  .filter-pill {
    display: inline-block; background: rgba(56,189,248,0.12); border: 1px solid rgba(56,189,248,0.25);
    color: #38BDF8; font-size: 11px; font-weight: 600; padding: 3px 10px;
    border-radius: 20px; margin: 2px 3px; letter-spacing: 0.3px;
  }

  /* ── Stale data warning ── */
  .stAlert { border-radius: 10px !important; font-family: 'Outfit', sans-serif !important; }

  /* ── Dataframe ── */
  [data-testid="stDataFrame"] { border: 1px solid #1E2D45 !important; border-radius: 12px !important; overflow: hidden !important; }
</style>
""", unsafe_allow_html=True)


# ─── DATA LOADING ────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def get_data():
    return utils.load_data()

try:
    df = get_data()
except Exception as e:
    st.error(f"Dataset load error: {e}")
    st.stop()


# ─── CHART LAYOUT HELPER ─────────────────────────────────────────────────────────
_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Outfit, sans-serif", color="#94A3B8"),
    margin=dict(t=10, b=10, l=10, r=10),
    hoverlabel=dict(bgcolor="#1A2740", font=dict(family="Outfit, sans-serif", color="#F8FAFC", size=12), bordercolor="#2D4060"),
    transition=dict(duration=400, easing="cubic-in-out"),
)
_DEF_XAXIS  = dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, linecolor="#1E2D45")
_DEF_YAXIS  = dict(showgrid=True,  gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None)
_DEF_LEGEND = dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#64748B", size=11), title_text="")

def cl(**overrides):
    """Merge base layout with per-chart overrides — zero duplicate key errors."""
    layout = {**_BASE}
    layout.update(overrides)
    layout.setdefault("xaxis",  _DEF_XAXIS)
    layout.setdefault("yaxis",  _DEF_YAXIS)
    layout.setdefault("legend", _DEF_LEGEND)
    return layout

CATEGORY_COLORS = px.colors.qualitative.Prism
PALETTE_SAFE    = ["#38BDF8","#10B981","#8B5CF6","#F59E0B","#EF4444","#EC4899","#06B6D4"]


# ─── TWO COLUMN MAIN LAYOUT ──────────────────────────────────────────────────────
# col_left acts as a persistent/collapsible filter pane in the left corner of the dashboard
col_left, col_right = st.columns([1.5, 4.5], gap="large")


# ─── LEFT COLUMN: REPORT CONTROLS & SIDEBAR FILTERS ──────────────────────────────
with col_left:
    st.markdown("""
    <div style="font-size:18px;font-weight:800;color:#F8FAFC;
                letter-spacing:0.5px;border-bottom:1px solid #1E2D45;
                padding-bottom:12px;margin-bottom:16px;">
      REPORT CONTROLS
    </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:11px;font-weight:700;color:#475569;
                text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;">
      Pages
    </div>""", unsafe_allow_html=True)

    page = st.radio("nav", label_visibility="collapsed", options=[
        "Executive Summary",
        "Category and Merchant Drilldown",
        "Transaction Ledger",
        "Savings Advisor"
    ])

    st.markdown('<hr style="margin:14px 0; border:none; border-top:1px solid #1E2D45;">', unsafe_allow_html=True)

    # Collapsible filter expander
    with st.expander("Toggle Hide/Show Filters", expanded=True):
        # User Profile
        all_users = ["All Users"] + sorted(df["user_name"].unique().tolist())
        selected_user = st.selectbox("User Profile", options=all_users, index=0)

        # User info card
        if selected_user != "All Users":
            ui = df[df["user_name"] == selected_user].iloc[0]
            st.markdown(f"""
            <div style="background:#0D1A2D;border:1px solid #1E2D45;border-radius:10px;
                        padding:10px 14px;margin-bottom:12px;">
              <div style="font-size:10px;text-transform:uppercase;color:#475569;font-weight:700;letter-spacing:0.6px;">Active Profile</div>
              <div style="font-size:16px;font-weight:700;color:#F8FAFC;margin-top:2px;">{ui['user_name']}</div>
              <div style="font-size:12px;color:#64748B;margin-top:4px;">{ui['city']} &nbsp;|&nbsp; {ui['profession']}</div>
            </div>""", unsafe_allow_html=True)
        else:
            selected_user = "All Users"

        st.markdown('<hr style="border:none;border-top:1px solid #1E2D45;margin:10px 0;">', unsafe_allow_html=True)

        # Date Range Slicer
        st.markdown('<div style="font-size:12px;font-weight:600;color:#64748B;margin-bottom:4px;text-transform:uppercase;letter-spacing:0.5px;">Date Range</div>', unsafe_allow_html=True)
        min_date = df["date"].min().date()
        max_date = df["date"].max().date()
        sel_dates = st.date_input(
            "Date Range", value=(min_date, max_date),
            min_value=min_date, max_value=max_date,
            label_visibility="collapsed"
        )

        st.markdown('<hr style="border:none;border-top:1px solid #1E2D45;margin:10px 0;">', unsafe_allow_html=True)

        # Category Multi-select
        st.markdown('<div style="font-size:12px;font-weight:600;color:#64748B;margin-bottom:4px;text-transform:uppercase;letter-spacing:0.5px;">Categories</div>', unsafe_allow_html=True)
        all_cats = sorted(df["category"].unique().tolist())
        sel_cats = st.multiselect("Categories", options=all_cats, default=[], label_visibility="collapsed",
                                  placeholder="All categories selected")

        st.markdown('<hr style="border:none;border-top:1px solid #1E2D45;margin:10px 0;">', unsafe_allow_html=True)

        # Merchant Dropdown
        st.markdown('<div style="font-size:12px;font-weight:600;color:#64748B;margin-bottom:4px;text-transform:uppercase;letter-spacing:0.5px;">Merchants</div>', unsafe_allow_html=True)
        all_merch = sorted(df["merchant_name"].unique().tolist())
        sel_merch = st.multiselect("Merchants", options=all_merch, default=[], label_visibility="collapsed",
                                   placeholder="All merchants selected")

        st.markdown('<hr style="border:none;border-top:1px solid #1E2D45;margin:10px 0;">', unsafe_allow_html=True)

        # Amount Range Slider
        st.markdown('<div style="font-size:12px;font-weight:600;color:#64748B;margin-bottom:4px;text-transform:uppercase;letter-spacing:0.5px;">Transaction Amount (INR)</div>', unsafe_allow_html=True)
        amt_min = float(df["amount"].min())
        amt_max = float(df["amount"].max())
        sel_amt = st.slider("Amount", min_value=amt_min, max_value=amt_max,
                            value=(amt_min, amt_max), format="%.0f",
                            label_visibility="collapsed")

        st.markdown('<hr style="border:none;border-top:1px solid #1E2D45;margin:10px 0;">', unsafe_allow_html=True)

        # Advanced Filters
        st.markdown('<div style="font-size:12px;font-weight:600;color:#64748B;margin-bottom:8px;text-transform:uppercase;letter-spacing:0.5px;">Advanced Options</div>', unsafe_allow_html=True)
        recur_opt   = st.selectbox("Recurring Transactions", ["All", "Recurring Only", "One-Time Only"], index=0)
        anomaly_opt = st.selectbox("Anomaly Filter", ["All", "Anomalies Only", "Normal Only"], index=0)


# ─── FILTER APPLICATION — wired to every chart ──────────────────────────────────
fdf = df.copy()

# 1. User
if selected_user != "All Users":
    fdf = fdf[fdf["user_name"] == selected_user]

# 2. Date range
if isinstance(sel_dates, (list, tuple)) and len(sel_dates) == 2:
    d0, d1 = sel_dates[0], sel_dates[1]
    fdf = fdf[(fdf["date"].dt.date >= d0) & (fdf["date"].dt.date <= d1)]

# 3. Category
if sel_cats:
    fdf = fdf[fdf["category"].isin(sel_cats)]

# 4. Merchant
if sel_merch:
    fdf = fdf[fdf["merchant_name"].isin(sel_merch)]

# 5. Amount
fdf = fdf[(fdf["amount"] >= sel_amt[0]) & (fdf["amount"] <= sel_amt[1])]

# 6. Recurring
if recur_opt == "Recurring Only":
    fdf = fdf[fdf["is_recurring"] == True]
elif recur_opt == "One-Time Only":
    fdf = fdf[fdf["is_recurring"] == False]

# 7. Anomaly
if anomaly_opt == "Anomalies Only":
    fdf = fdf[fdf["is_anomaly"] == True]
elif anomaly_opt == "Normal Only":
    fdf = fdf[fdf["is_anomaly"] == False]

# Derived sub-frames — used by every chart
inc_df = fdf[fdf["type"] == "Income"]
exp_df = fdf[fdf["type"] == "Expense"]


# ─── ACTIVE FILTER PILLS (shown below header) ───────────────────────────────────
active_pills = []
if selected_user != "All Users":
    active_pills.append(f"User: {selected_user}")
if sel_cats:
    active_pills.append(f"Categories: {', '.join(sel_cats)}")
if sel_merch:
    active_pills.append(f"Merchants: {len(sel_merch)} selected")
if sel_amt != (float(df['amount'].min()), float(df['amount'].max())):
    active_pills.append(f"Amount: INR {sel_amt[0]:,.0f} – {sel_amt[1]:,.0f}")
if recur_opt != "All":
    active_pills.append(recur_opt)
if anomaly_opt != "All":
    active_pills.append(anomaly_opt)


# ─── RIGHT COLUMN: DASHBOARD CONTENT & VISUALIZATIONS ────────────────────────────
with col_right:
    # ─── DASHBOARD HEADER ────────────────────────────────────────────────────────
    period_label = "N/A"
    if not fdf.empty:
        period_label = f"{fdf['date'].min().strftime('%d %b %Y')} — {fdf['date'].max().strftime('%d %b %Y')}"

    suffix = f"/ {selected_user}" if selected_user != "All Users" else "/ All Profiles"

    h_col1, h_col2 = st.columns([3.5, 1.5])

    with h_col1:
        st.markdown(f"""
        <div>
          <div class="dash-title">PORTFOLIO ANALYTICS</div>
          <div class="dash-subtitle" style="margin-top: 4px;">Personal Finance Management Dashboard {suffix}</div>
        </div>
        """, unsafe_allow_html=True)

    with h_col2:
        st.markdown(f"""
        <div style="text-align:right; margin-top: 2px;">
          <div class="dash-badge">Reporting Period</div>
          <div class="dash-period" style="margin-top: 2px;">{period_label}</div>
        </div>
        """, unsafe_allow_html=True)

    # Add a bottom border line below the whole header row
    st.markdown('<div style="border-bottom: 1px solid #1E2D45; margin-bottom: 22px; margin-top: 10px;"></div>', unsafe_allow_html=True)

    # Active filter pills row
    if active_pills:
        pills_html = " ".join(f'<span class="filter-pill">{p}</span>' for p in active_pills)
        st.markdown(f'<div style="margin-bottom:16px;">{pills_html}</div>', unsafe_allow_html=True)

    # Empty state guard
    if fdf.empty:
        st.warning("No transactions match the selected filters. Please adjust the controls.")
        st.stop()

    # ─── KPI CALCULATIONS ────────────────────────────────────────────────────────
    total_inc  = inc_df["amount"].sum()
    total_exp  = exp_df["amount"].sum()
    net_sav    = total_inc - total_exp
    sav_rate   = (net_sav / total_inc * 100) if total_inc > 0 else 0.0
    avg_health = fdf["financial_health_score"].mean()
    top_cat    = exp_df.groupby("category")["amount"].sum().idxmax() if not exp_df.empty else "N/A"
    tx_count   = len(fdf)

    # ─── GSAP KPI CARDS ─────────────────────────────────────────────────────────
    kpi_html = f"""<!DOCTYPE html>
    <html>
    <head>
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&display=swap');
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{ background: transparent; font-family: 'Outfit', sans-serif; overflow: hidden; }}
      .krow {{ display: flex; gap: 12px; width: 100%; }}
      .kcard {{
        flex: 1; background: #141D2F; border: 1px solid #1E2D45;
        border-radius: 14px; padding: 14px 18px 12px;
        position: relative; overflow: hidden;
        display: flex; flex-direction: column; gap: 5px;
        box-shadow: 0 4px 16px rgba(0,0,0,0.2);
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
        cursor: default;
      }}
      .kcard:hover {{
        transform: translateY(-3px); box-shadow: 0 8px 24px rgba(0,0,0,0.3);
        border-color: rgba(56,189,248,0.35);
      }}
      .kcard .bar {{ position: absolute; top: 0; left: 0; width: 3px; height: 100%; border-radius: 14px 0 0 14px; }}
      .lbl {{ font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.9px; color: #475569; }}
      .val {{ font-size: 20px; font-weight: 800; color: #F8FAFC; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; line-height: 1.1; }}
      .sub {{ font-size: 11px; color: #475569; font-weight: 500; }}
      .g {{ background: linear-gradient(180deg, #10B981, #059669); }}
      .r {{ background: linear-gradient(180deg, #EF4444, #DC2626); }}
      .b {{ background: linear-gradient(180deg, #3B82F6, #2563EB); }}
      .p {{ background: linear-gradient(180deg, #8B5CF6, #7C3AED); }}
      .a {{ background: linear-gradient(180deg, #F59E0B, #D97706); }}
      .s {{ background: linear-gradient(180deg, #38BDF8, #0EA5E9); }}
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
    </head>
    <body>
    <div class="krow">
      <div class="kcard"><div class="bar g"></div><div class="lbl">Total Income</div><div class="val">INR {total_inc:,.0f}</div><div class="sub">Credits &amp; Salary</div></div>
      <div class="kcard"><div class="bar r"></div><div class="lbl">Total Expenses</div><div class="val">INR {total_exp:,.0f}</div><div class="sub">All Debits &amp; Outflows</div></div>
      <div class="kcard"><div class="bar b"></div><div class="lbl">Net Savings</div><div class="val">INR {net_sav:,.0f}</div><div class="sub">Income minus Expenses</div></div>
      <div class="kcard"><div class="bar p"></div><div class="lbl">Savings Rate</div><div class="val">{sav_rate:.1f}%</div><div class="sub">Benchmark: 20.0%</div></div>
      <div class="kcard"><div class="bar a"></div><div class="lbl">Top Category</div><div class="val" style="font-size:15px;">{top_cat}</div><div class="sub">Highest outflow sector</div></div>
      <div class="kcard"><div class="bar s"></div><div class="lbl">Health Score</div><div class="val">{avg_health:.1f}<span style="font-size:12px;color:#475569;">/100</span></div><div class="sub">{tx_count:,} transactions</div></div>
    </div>
    <script>
      gsap.set(".kcard", {{ opacity: 0, y: 28 }});
      gsap.to(".kcard", {{ opacity: 1, y: 0, stagger: 0.09, duration: 0.7, ease: "power3.out", delay: 0.05 }});
    </script>
    </body>
    </html>"""
    st.components.v1.html(kpi_html, height=115)
    st.markdown('<div style="height:6px;"></div>', unsafe_allow_html=True)


    # ═══════════════════════════════════════════════════════════════════════════════
    #  PAGE: EXECUTIVE SUMMARY
    # ═══════════════════════════════════════════════════════════════════════════════
    if page == "Executive Summary":
        # ─── EXECUTIVE FINANCIAL BRIEFING PANEL ──────────────────────────────────────
        st.markdown('<div class="section-title">Executive Financial Briefing</div>', unsafe_allow_html=True)
        
        if "briefing_type" not in st.session_state:
            st.session_state.briefing_type = "All Transactions"
            
        b_col1, b_col2, b_col3, b_col4 = st.columns(4)
        
        with b_col1:
            is_active = (st.session_state.briefing_type == "All Transactions")
            btn_label = "● All Transactions" if is_active else "All Transactions"
            if st.button(btn_label, use_container_width=True, key="btn_brief_all"):
                st.session_state.briefing_type = "All Transactions"
                st.rerun()
                
        with b_col2:
            is_active = (st.session_state.briefing_type == "Expense Summary")
            btn_label = "● Expense Summary (Debits)" if is_active else "Expense Summary (Debits)"
            if st.button(btn_label, use_container_width=True, key="btn_brief_deb"):
                st.session_state.briefing_type = "Expense Summary"
                st.rerun()
                
        with b_col3:
            is_active = (st.session_state.briefing_type == "Income Summary")
            btn_label = "● Income Summary (Credits)" if is_active else "Income Summary (Credits)"
            if st.button(btn_label, use_container_width=True, key="btn_brief_cred"):
                st.session_state.briefing_type = "Income Summary"
                st.rerun()
                
        with b_col4:
            is_active = (st.session_state.briefing_type == "Savings Suggestions")
            btn_label = "● Savings Suggestions" if is_active else "Savings Suggestions"
            if st.button(btn_label, use_container_width=True, key="btn_brief_sug"):
                st.session_state.briefing_type = "Savings Suggestions"
                st.rerun()
                
        st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
        
        if st.session_state.briefing_type == "All Transactions":
            briefing_text = utils.generate_all_transactions_summary(fdf)
            st.markdown(f"""
            <div style="background-color:#161F30; border:1px solid #1E2D45; border-radius:12px; padding:20px; box-shadow: 0 4px 16px rgba(0,0,0,0.2); margin-bottom: 24px;">
              <div style="font-size:11px; font-weight:700; color:#38BDF8; text-transform:uppercase; letter-spacing:0.8px; margin-bottom:8px;">Portfolio Overview Narrative</div>
              <div style="font-size:14px; line-height:1.6; color:#E2E8F0; font-family:'Outfit', sans-serif;">{briefing_text}</div>
            </div>""", unsafe_allow_html=True)
            
        elif st.session_state.briefing_type == "Expense Summary":
            briefing_text = utils.generate_debit_summary(exp_df)
            st.markdown(f"""
            <div style="background-color:#161F30; border:1px solid #1E2D45; border-radius:12px; padding:20px; box-shadow: 0 4px 16px rgba(0,0,0,0.2); margin-bottom: 24px;">
              <div style="font-size:11px; font-weight:700; color:#EF4444; text-transform:uppercase; letter-spacing:0.8px; margin-bottom:8px;">Outflow Analysis & Debit Narrative</div>
              <div style="font-size:14px; line-height:1.6; color:#E2E8F0; font-family:'Outfit', sans-serif;">{briefing_text}</div>
            </div>""", unsafe_allow_html=True)
            
        elif st.session_state.briefing_type == "Income Summary":
            briefing_text = utils.generate_credit_summary(inc_df)
            st.markdown(f"""
            <div style="background-color:#161F30; border:1px solid #1E2D45; border-radius:12px; padding:20px; box-shadow: 0 4px 16px rgba(0,0,0,0.2); margin-bottom: 24px;">
              <div style="font-size:11px; font-weight:700; color:#10B981; text-transform:uppercase; letter-spacing:0.8px; margin-bottom:8px;">Incoming Cashflow & Credit Narrative</div>
              <div style="font-size:14px; line-height:1.6; color:#E2E8F0; font-family:'Outfit', sans-serif;">{briefing_text}</div>
            </div>""", unsafe_allow_html=True)
            
        elif st.session_state.briefing_type == "Savings Suggestions":
            suggestions = utils.get_savings_suggestions(df, selected_user)[:4]
            badge_styles = {
                "Critical": "background:rgba(239,68,68,0.15);color:#F87171;border:1px solid rgba(239,68,68,0.3);",
                "Warning":  "background:rgba(245,158,11,0.15);color:#FCD34D;border:1px solid rgba(245,158,11,0.3);",
                "Caution":  "background:rgba(234,179,8,0.15);color:#FDE047;border:1px solid rgba(234,179,8,0.3);",
                "Success":  "background:rgba(16,185,129,0.15);color:#34D399;border:1px solid rgba(16,185,129,0.3);",
                "Info":     "background:rgba(59,130,246,0.15);color:#93C5FD;border:1px solid rgba(59,130,246,0.3);",
            }
            suggestions_html = ""
            for s in suggestions:
                bstyle = badge_styles.get(s["level"], badge_styles["Info"])
                suggestions_html += f"""
                <div style="background:#141D2F; border:1px solid #1E2D45; border-radius:10px; padding:12px 18px; margin-bottom:8px; display:flex; flex-direction:column; gap:4px;">
                  <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:9px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px; padding:2px 6px; border-radius:3px; {bstyle}">{s['level']}</span>
                    <span style="font-size:10px; font-weight:700; color:#64748B; text-transform:uppercase;">{s['impact']}</span>
                  </div>
                  <div style="font-size:13.5px; font-weight:700; color:#F1F5F9; margin-top:2px;">{s['title']}</div>
                  <div style="font-size:12px; color:#94A3B8; line-height:1.4;">{s['description']}</div>
                </div>"""
            st.markdown(f"""
            <div style="background-color:#161F30; border:1px solid #1E2D45; border-radius:12px; padding:20px; box-shadow: 0 4px 16px rgba(0,0,0,0.2); margin-bottom: 24px;">
              <div style="font-size:11px; font-weight:700; color:#8B5CF6; text-transform:uppercase; letter-spacing:0.8px; margin-bottom:12px;">Savings Advisor Recommendations Briefing</div>
              <div style="display:flex; flex-direction:column; gap:8px;">{suggestions_html}</div>
            </div>""", unsafe_allow_html=True)
            
        st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)
        col_a, col_b = st.columns(2, gap="medium")

        # ── Donut: Spending by Category
        with col_a:
            st.markdown('<div class="section-title">Spending by Category</div>', unsafe_allow_html=True)
            if not exp_df.empty:
                cat_grp = exp_df.groupby("category")["amount"].sum().reset_index().sort_values("amount", ascending=False)
                fig = px.pie(cat_grp, values="amount", names="category",
                             hole=0.52, color_discrete_sequence=CATEGORY_COLORS)
                fig.update_traces(
                    textposition="inside", textinfo="percent",
                    hovertemplate="<b>%{label}</b><br>INR %{value:,.0f}<br>%{percent}<extra></extra>",
                    pull=[0.03] * len(cat_grp)
                )
                fig.update_layout(**cl(
                    height=320, showlegend=True,
                    legend=dict(orientation="h", y=-0.28, x=0.5, xanchor="center",
                                bgcolor="rgba(0,0,0,0)", font=dict(size=10, color="#64748B"), title_text=""),
                ))
                st.plotly_chart(fig, width='stretch', config={"displayModeBar": False})
            else:
                st.info("No expense records for this period.")

        # ── Pie: Payment Mode
        with col_b:
            st.markdown('<div class="section-title">Payment Mode Distribution</div>', unsafe_allow_html=True)
            if not exp_df.empty:
                mode_grp = exp_df.groupby("payment_mode")["amount"].sum().reset_index().sort_values("amount", ascending=False)
                fig2 = px.pie(mode_grp, values="amount", names="payment_mode",
                              color_discrete_sequence=PALETTE_SAFE)
                fig2.update_traces(
                    textposition="inside", textinfo="percent",
                    hovertemplate="<b>%{label}</b><br>INR %{value:,.0f}<br>%{percent}<extra></extra>"
                )
                fig2.update_layout(**cl(
                    height=320, showlegend=True,
                    legend=dict(orientation="h", y=-0.28, x=0.5, xanchor="center",
                                bgcolor="rgba(0,0,0,0)", font=dict(size=10, color="#64748B"), title_text=""),
                ))
                st.plotly_chart(fig2, width='stretch', config={"displayModeBar": False})
            else:
                st.info("No expense records for this period.")

        st.markdown('<hr class="chart-row-divider">', unsafe_allow_html=True)
        col_c, col_d = st.columns(2, gap="medium")

        # ── Line: Income vs Expense Trend
        with col_c:
            st.markdown('<div class="section-title">Monthly Income vs Expense Trend</div>', unsafe_allow_html=True)
            monthly = fdf.groupby(["year_month", "type"])["amount"].sum().reset_index()
            if not monthly.empty:
                fig3 = px.line(monthly, x="year_month", y="amount", color="type",
                               color_discrete_map={"Income": "#10B981", "Expense": "#EF4444"}, markers=True)
                fig3.update_traces(line=dict(width=2.5), marker=dict(size=7, line=dict(width=1.5, color="#0B0F19")))
                fig3.update_layout(**cl(
                    height=300, hovermode="x unified",
                    xaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, linecolor="#1E2D45"),
                    yaxis=dict(showgrid=True, gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None),
                    legend=dict(orientation="h", y=1.08, x=1, xanchor="right",
                                bgcolor="rgba(0,0,0,0)", font=dict(size=11, color="#64748B"), title_text=""),
                ))
                st.plotly_chart(fig3, width='stretch', config={"displayModeBar": False})
            else:
                st.info("Insufficient data for trend lines.")

        # ── Heatmap: Day-of-week spending
        with col_d:
            st.markdown('<div class="section-title">Day-of-Week Spending Heatmap</div>', unsafe_allow_html=True)
            if not exp_df.empty:
                dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                dow_grp = exp_df.groupby(["day_of_week", "category"])["amount"].sum().reset_index()
                pivot = (dow_grp.pivot(index="category", columns="day_of_week", values="amount")
                         .fillna(0).reindex(columns=dow_order, fill_value=0))
                fig4 = go.Figure(go.Heatmap(
                    z=pivot.values, x=list(pivot.columns), y=list(pivot.index),
                    colorscale=[[0.0,"#0D1526"],[0.25,"#1A3A5C"],[0.6,"#0EA5E9"],[1.0,"#38BDF8"]],
                    showscale=True,
                    colorbar=dict(thickness=10, len=0.8, tickfont=dict(color="#64748B", size=9), outlinewidth=0),
                    hovertemplate="Day: <b>%{x}</b><br>Category: <b>%{y}</b><br>INR %{z:,.0f}<extra></extra>"
                ))
                fig4.update_layout(**cl(
                    height=300, showlegend=False,
                    xaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None),
                    yaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None),
                ))
                st.plotly_chart(fig4, width='stretch', config={"displayModeBar": False})
            else:
                st.info("Insufficient records for heatmap.")

        st.markdown('<hr class="chart-row-divider">', unsafe_allow_html=True)
        col_e, col_f = st.columns(2, gap="medium")

        # ── Cumulative Savings Trend (Area Chart)
        with col_e:
            st.markdown('<div class="section-title">Cumulative Net Savings Trend</div>', unsafe_allow_html=True)
            savings_calc = fdf.groupby(["year_month", "type"])["amount"].sum().unstack(fill_value=0.0).reset_index()
            if "Income" not in savings_calc.columns:
                savings_calc["Income"] = 0.0
            if "Expense" not in savings_calc.columns:
                savings_calc["Expense"] = 0.0
            savings_calc["Net Savings"] = savings_calc["Income"] - savings_calc["Expense"]
            savings_calc = savings_calc.sort_values("year_month").reset_index(drop=True)
            
            if not savings_calc.empty:
                savings_calc["Cumulative Savings"] = savings_calc["Net Savings"].cumsum()
                fig_cum = go.Figure()
                fig_cum.add_trace(go.Scatter(
                    x=savings_calc["year_month"],
                    y=savings_calc["Cumulative Savings"],
                    mode="lines+markers",
                    line=dict(color="#8B5CF6", width=2.5, shape="spline"),
                    marker=dict(size=7, color="#8B5CF6", line=dict(width=1.5, color="#0B0F19")),
                    fill="tozeroy",
                    fillcolor="rgba(139,92,246,0.08)",
                    hovertemplate="<b>%{x}</b><br>Cumulative Savings: INR %{y:,.0f}<extra></extra>"
                ))
                fig_cum.update_layout(**cl(
                    height=300,
                    xaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, linecolor="#1E2D45"),
                    yaxis=dict(showgrid=True, gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None),
                ))
                st.plotly_chart(fig_cum, width='stretch', config={"displayModeBar": False})
            else:
                st.info("Insufficient data for cumulative savings trend.")

        # ── Payment Mode vs Category Breakdown (Stacked Bar)
        with col_f:
            st.markdown('<div class="section-title">Payment Channel Selection by Category</div>', unsafe_allow_html=True)
            if not exp_df.empty:
                pay_cat = exp_df.groupby(["category", "payment_mode"])["amount"].sum().reset_index()
                fig_pay_cat = px.bar(
                    pay_cat, x="category", y="amount", color="payment_mode",
                    barmode="stack", color_discrete_sequence=PALETTE_SAFE
                )
                fig_pay_cat.update_traces(
                    hovertemplate="<b>%{x}</b><br>%{fullData.name}: INR %{y:,.0f}<extra></extra>",
                    marker_line_width=0
                )
                fig_pay_cat.update_layout(**cl(
                    height=300,
                    xaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, linecolor="#1E2D45"),
                    yaxis=dict(showgrid=True, gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None),
                    legend=dict(orientation="h", y=-0.3, x=0.5, xanchor="center",
                                bgcolor="rgba(0,0,0,0)", font=dict(size=9, color="#64748B"), title_text=""),
                ))
                st.plotly_chart(fig_pay_cat, width='stretch', config={"displayModeBar": False})
            else:
                st.info("No expense records for category breakdown.")


    # ═══════════════════════════════════════════════════════════════════════════════
    #  PAGE: CATEGORY & MERCHANT DRILLDOWN
    # ═══════════════════════════════════════════════════════════════════════════════
    elif page == "Category and Merchant Drilldown":
        col_a, col_b = st.columns(2, gap="medium")

        # ── Grouped Bar: Monthly Income vs Expense
        with col_a:
            st.markdown('<div class="section-title">Monthly Income vs Expense Comparison</div>', unsafe_allow_html=True)
            monthly_type = fdf.groupby(["year_month", "type"])["amount"].sum().reset_index()
            if not monthly_type.empty:
                fig5 = px.bar(monthly_type, x="year_month", y="amount", color="type",
                              barmode="group",
                              color_discrete_map={"Income": "#10B981", "Expense": "#EF4444"})
                fig5.update_traces(
                    hovertemplate="<b>%{x}</b><br>%{fullData.name}: INR %{y:,.0f}<extra></extra>",
                    marker_line_width=0
                )
                fig5.update_layout(**cl(
                    height=340, bargap=0.3, bargroupgap=0.08,
                    xaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, linecolor="#1E2D45"),
                    yaxis=dict(showgrid=True, gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None),
                    legend=dict(orientation="h", y=1.08, x=1, xanchor="right",
                                bgcolor="rgba(0,0,0,0)", font=dict(size=11, color="#64748B"), title_text=""),
                ))
                st.plotly_chart(fig5, width='stretch', config={"displayModeBar": False})
            else:
                st.info("No monthly data available.")

        # ── Stacked Bar: Merchant-wise spending by category
        with col_b:
            st.markdown('<div class="section-title">Top Merchant Outflow by Category (Stacked)</div>', unsafe_allow_html=True)
            if not exp_df.empty:
                top12 = exp_df.groupby("merchant_name")["amount"].sum().nlargest(12).index
                merch_cat = (exp_df[exp_df["merchant_name"].isin(top12)]
                             .groupby(["merchant_name", "category"])["amount"].sum().reset_index())
                fig6 = px.bar(merch_cat, y="merchant_name", x="amount",
                              color="category", orientation="h", barmode="stack",
                              color_discrete_sequence=CATEGORY_COLORS)
                fig6.update_traces(
                    hovertemplate="<b>%{y}</b><br>%{fullData.name}: INR %{x:,.0f}<extra></extra>",
                    marker_line_width=0
                )
                fig6.update_layout(**cl(
                    height=340,
                    xaxis=dict(showgrid=True, gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None),
                    yaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, categoryorder="total ascending"),
                    legend=dict(orientation="h", y=-0.25, x=0.5, xanchor="center",
                                bgcolor="rgba(0,0,0,0)", font=dict(size=9, color="#64748B"), title_text=""),
                ))
                st.plotly_chart(fig6, width='stretch', config={"displayModeBar": False})
            else:
                st.info("No expense merchant data available.")

        st.markdown('<hr class="chart-row-divider">', unsafe_allow_html=True)
        col_c, col_d = st.columns(2, gap="medium")

        # ── Stacked Bar: Monthly Category Breakdown
        with col_c:
            st.markdown('<div class="section-title">Monthly Expense Category Breakdown</div>', unsafe_allow_html=True)
            if not exp_df.empty:
                mon_cat = exp_df.groupby(["year_month", "category"])["amount"].sum().reset_index()
                fig7 = px.bar(mon_cat, x="year_month", y="amount", color="category",
                              barmode="stack", color_discrete_sequence=CATEGORY_COLORS)
                fig7.update_traces(
                    hovertemplate="<b>%{x}</b><br>%{fullData.name}: INR %{y:,.0f}<extra></extra>",
                    marker_line_width=0
                )
                fig7.update_layout(**cl(
                    height=320,
                    xaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, linecolor="#1E2D45"),
                    yaxis=dict(showgrid=True, gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None),
                    legend=dict(orientation="h", y=-0.3, x=0.5, xanchor="center",
                                bgcolor="rgba(0,0,0,0)", font=dict(size=9, color="#64748B"), title_text=""),
                ))
                st.plotly_chart(fig7, width='stretch', config={"displayModeBar": False})
            else:
                st.info("No category breakdown data available.")

        # ── Area Line: Financial Health Score Trend
        with col_d:
            st.markdown('<div class="section-title">Financial Health Score Trend</div>', unsafe_allow_html=True)
            health_trend = fdf.groupby("year_month")["financial_health_score"].mean().reset_index()
            if not health_trend.empty:
                fig8 = go.Figure()
                fig8.add_trace(go.Scatter(
                    x=health_trend["year_month"],
                    y=health_trend["financial_health_score"],
                    mode="lines+markers",
                    line=dict(color="#8B5CF6", width=2.5, shape="spline"),
                    marker=dict(size=7, color="#8B5CF6", line=dict(width=1.5, color="#0B0F19")),
                    fill="tozeroy", fillcolor="rgba(139,92,246,0.08)",
                    hovertemplate="<b>%{x}</b><br>Health Score: %{y:.1f}<extra></extra>"
                ))
                fig8.add_hline(y=70, line_dash="dot", line_color="#F59E0B",
                               annotation_text="Target: 70", annotation_position="right",
                               annotation_font_color="#F59E0B", annotation_font_size=10)
                fig8.update_layout(**cl(
                    height=320, showlegend=False,
                    xaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, linecolor="#1E2D45"),
                    yaxis=dict(showgrid=True, gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None, range=[0, 110]),
                ))
                st.plotly_chart(fig8, width='stretch', config={"displayModeBar": False})
            else:
                st.info("No health score data available.")

        st.markdown('<hr class="chart-row-divider">', unsafe_allow_html=True)
        col_g, col_h = st.columns(2, gap="medium")

        # ── Category Outliers Box Plot
        with col_g:
            st.markdown('<div class="section-title">Category Spending Outliers & Spread</div>', unsafe_allow_html=True)
            if not exp_df.empty:
                fig_box = px.box(
                    exp_df, x="category", y="amount",
                    color="category", color_discrete_sequence=CATEGORY_COLORS
                )
                fig_box.update_layout(**cl(
                    height=320, showlegend=False,
                    xaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, linecolor="#1E2D45"),
                    yaxis=dict(showgrid=True, gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None),
                ))
                st.plotly_chart(fig_box, width='stretch', config={"displayModeBar": False})
            else:
                st.info("No expense data available for box plot.")

        # ── Anomaly Cost & Count by Category
        with col_h:
            st.markdown('<div class="section-title">Anomaly Outflows & Frequency by Category</div>', unsafe_allow_html=True)
            anom_df = fdf[fdf["is_anomaly"] == True]
            if not anom_df.empty:
                anom_grp = anom_df.groupby("category").agg(
                    total_amount=("amount", "sum"),
                    count=("transaction_id", "count")
                ).reset_index().sort_values("total_amount", ascending=False)
                
                fig_anom = px.bar(
                    anom_grp, x="category", y="total_amount",
                    color_discrete_sequence=["#EF4444"],
                    text="count"
                )
                fig_anom.update_traces(
                    texttemplate="%{text} anom", textposition="outside",
                    hovertemplate="<b>%{x}</b><br>Total Anomaly: INR %{y:,.0f}<br>Count: %{text}<extra></extra>",
                    marker_line_width=0
                )
                fig_anom.update_layout(**cl(
                    height=320,
                    xaxis=dict(showgrid=False, tickfont=dict(color="#64748B", size=9), title=None, linecolor="#1E2D45"),
                    yaxis=dict(showgrid=True, gridcolor="#1A2740", tickfont=dict(color="#64748B", size=9), title=None),
                ))
                st.plotly_chart(fig_anom, width='stretch', config={"displayModeBar": False})
            else:
                st.info("No anomalous transactions detected in this scope.")


    # ═══════════════════════════════════════════════════════════════════════════════
    #  PAGE: TRANSACTION LEDGER
    # ═══════════════════════════════════════════════════════════════════════════════
    elif page == "Transaction Ledger":
        hcol, scol = st.columns([3, 1], gap="medium")
        with hcol:
            st.markdown('<div class="section-title">Sortable Transaction Ledger</div>', unsafe_allow_html=True)
        with scol:
            sort_col = st.selectbox("Sort by", ["date", "amount", "merchant_name", "category"],
                                    label_visibility="collapsed")

        search = st.text_input("", placeholder="Search by transaction ID, merchant, category, or city...",
                                label_visibility="collapsed")

        ledger = fdf.copy()

        if search.strip():
            mask = (
                ledger["transaction_id"].str.contains(search, case=False, na=False) |
                ledger["merchant_name"].str.contains(search, case=False, na=False) |
                ledger["category"].str.contains(search, case=False, na=False) |
                ledger["city"].str.contains(search, case=False, na=False)
            )
            ledger = ledger[mask]

        ledger = ledger.sort_values(sort_col, ascending=(sort_col != "date"))

        display_cols = ["transaction_id", "date", "merchant_name", "category",
                        "amount", "payment_mode", "type", "is_recurring", "is_anomaly", "anomaly_reason"]
        ledger_disp = ledger[display_cols].copy()
        ledger_disp["date"] = ledger_disp["date"].dt.strftime("%d %b %Y")

        def row_style(row):
            if row["is_anomaly"]:
                return ["background-color: rgba(239,68,68,0.12); color:#FCA5A5;"] * len(row)
            elif row["type"] == "Income":
                return ["background-color: rgba(16,185,129,0.08); color:#6EE7B7;"] * len(row)
            else:
                return ["color:#CBD5E1;"] * len(row)

        if not ledger_disp.empty:
            st.dataframe(
                ledger_disp.style.apply(row_style, axis=1).format({"amount": "INR {:,.2f}"}),
                hide_index=True, height=560
            )
            st.caption(f"{len(ledger_disp):,} records — filtered from {len(df):,} total transactions")
        else:
            st.info("No records match your search criteria.")


    # ═══════════════════════════════════════════════════════════════════════════════
    #  PAGE: SAVINGS ADVISOR
    # ═══════════════════════════════════════════════════════════════════════════════
    elif page == "Savings Advisor":
        st.markdown('<div class="section-title">Dynamic Savings and Financial Recommendations</div>', unsafe_allow_html=True)

        suggestions = utils.get_savings_suggestions(df, selected_user)

        if not suggestions:
            st.info("No recommendations generated for the current filter scope.")
        else:
            badge_styles = {
                "Critical": "background:rgba(239,68,68,0.15);color:#F87171;border:1px solid rgba(239,68,68,0.3);",
                "Warning":  "background:rgba(245,158,11,0.15);color:#FCD34D;border:1px solid rgba(245,158,11,0.3);",
                "Caution":  "background:rgba(234,179,8,0.15);color:#FDE047;border:1px solid rgba(234,179,8,0.3);",
                "Success":  "background:rgba(16,185,129,0.15);color:#34D399;border:1px solid rgba(16,185,129,0.3);",
                "Info":     "background:rgba(59,130,246,0.15);color:#93C5FD;border:1px solid rgba(59,130,246,0.3);",
            }
            impact_colors = {
                "Critical Impact": "#F87171",
                "High Impact":     "#FBBF24",
                "Medium Impact":   "#60A5FA",
                "Low Impact":      "#34D399",
            }

            cards_parts = []
            for s in suggestions:
                bstyle = badge_styles.get(s["level"], badge_styles["Info"])
                icolor = impact_colors.get(s["impact"], "#94A3B8")
                cards_parts.append(f"""
                <div class="scard">
                  <div class="sleft">
                    <span class="sbadge" style="{bstyle}">{s['level']}</span>
                    <div class="stitle">{s['title']}</div>
                    <div class="sdesc">{s['description']}</div>
                  </div>
                  <div class="sright">
                    <div class="simpact" style="color:{icolor};">{s['impact']}</div>
                  </div>
                </div>""")

            advisor_html = f"""<!DOCTYPE html>
            <html>
            <head>
            <style>
              @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap');
              * {{ box-sizing: border-box; margin: 0; padding: 0; }}
              body {{ background: transparent; font-family: 'Outfit', sans-serif; padding: 2px 0; }}
              .scard {{
                background: #141D2F; border: 1px solid #1E2D45; border-radius: 14px;
                padding: 18px 22px; margin-bottom: 10px;
                display: flex; align-items: center; justify-content: space-between; gap: 20px;
                box-shadow: 0 4px 16px rgba(0,0,0,0.2);
                transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
                cursor: default;
              }}
              .scard:hover {{ transform: translateY(-2px); box-shadow: 0 8px 28px rgba(0,0,0,0.3); border-color: rgba(56,189,248,0.3); }}
              .sleft {{ flex: 1; display: flex; flex-direction: column; gap: 6px; }}
              .sright {{ text-align: right; min-width: 110px; }}
              .sbadge {{ display: inline-block; font-size: 9.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; padding: 3px 9px; border-radius: 4px; width: fit-content; }}
              .stitle {{ font-size: 15px; font-weight: 700; color: #F1F5F9; line-height: 1.2; }}
              .sdesc {{ font-size: 13px; color: #64748B; line-height: 1.6; }}
              .simpact {{ font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; }}
            </style>
            <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
            </head>
            <body>
              <div id="wrap">
                {"".join(cards_parts)}
              </div>
              <script>
                gsap.set(".scard", {{ opacity: 0, y: 30, scale: 0.98 }});
                gsap.to(".scard", {{ opacity: 1, y: 0, scale: 1, stagger: 0.1, duration: 0.72, ease: "power3.out", delay: 0.05 }});
              </script>
            </body>
            </html>"""

            st.components.v1.html(advisor_html, height=len(suggestions) * 130 + 40, scrolling=True)
