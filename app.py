import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="LocalStock Intelligence",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Theme toggle stored in session state ──
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = True

# ── Dynamic CSS based on theme ──
dark = st.session_state.dark_mode
sidebar_bg     = "#0f172a" if dark else "#f1f5f9"
sidebar_text   = "#e2e8f0" if dark else "#1e293b"
metric_bg      = "#1e293b" if dark else "#f8fafc"
metric_border  = "#334155" if dark else "#e2e8f0"
page_bg        = "#0f172a" if dark else "#ffffff"

st.markdown(f"""
<style>
    /* ── Sidebar ── */
    [data-testid="stSidebar"] {{
        background: {sidebar_bg};
    }}
    [data-testid="stSidebar"] * {{
        color: {sidebar_text} !important;
    }}
    [data-testid="stSidebar"] .stRadio label {{
        font-size: 14px;
        padding: 6px 0;
    }}

    /* ── Page layout ── */
    .block-container {{
        padding-top: 1.5rem;
        padding-bottom: 1.5rem;
    }}
    h2 {{ font-size: 1.5rem; font-weight: 600; }}
    h3 {{ font-size: 1.15rem; font-weight: 600; }}

    /* ── KPI metric cards with coloured top border ── */
    div[data-testid="metric-container"] {{
        background: {metric_bg};
        border: 1px solid {metric_border};
        border-top: 3px solid #2563eb;
        border-radius: 10px;
        padding: 14px 18px !important;
        transition: box-shadow 0.2s;
    }}
    div[data-testid="metric-container"]:hover {{
        box-shadow: 0 4px 16px rgba(37,99,235,0.15);
    }}
    .stMetric label {{ font-size: 12px; color: #64748b; }}

    div[data-testid="stHorizontalBlock"] > div {{ min-width: 0; }}
    .stAlert {{ border-radius: 8px; }}

    /* ── Active nav item highlight ── */
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] label[data-baseweb="radio"] {{
        border-radius: 6px;
        padding: 4px 8px;
    }}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    try:
        df_raw = pd.read_csv("localstock_survey_raw.csv")
        df_enc = pd.read_csv("localstock_survey_encoded.csv")
    except FileNotFoundError:
        st.error("Data files not found. Ensure localstock_survey_raw.csv and localstock_survey_encoded.csv are in the same directory.")
        st.stop()
    if 'target_enc' not in df_enc.columns:
        df_enc['target_enc'] = (df_raw['target_interested'] == 'Interested').astype(int)
    return df_raw, df_enc


def main():
    df_raw, df_enc = load_data()

    # ── Sidebar ──
    with st.sidebar:
        st.markdown("## 🛒 LocalStock")
        st.markdown("**Intelligence Dashboard**")
        st.markdown("*Data-Driven Decision Engine*")

        # Dark/Light toggle
        theme_label = "☀️ Light Mode" if dark else "🌙 Dark Mode"
        if st.button(theme_label, use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

        st.markdown("---")

        pages = {
            "📊 Executive Overview":     "overview",
            "🔍 Data Explorer":          "explorer",
            "👥 Customer Segmentation":  "clustering",
            "🔗 Product Associations":   "association",
            "🎯 Conversion Predictor":   "classification",
            "💰 Spending Power Model":   "regression",
            "🗺️ City & Market Targeting": "city",
            "📈 Deep Insights":          "insights",
            "🔮 New Customer Predictor": "upload",
        }

        selected_label = st.radio("Navigation", list(pages.keys()))
        selected_page  = pages[selected_label]

        st.markdown("---")
        st.markdown("**Dataset Summary**")
        st.markdown(f"- Respondents: **{len(df_raw):,}**")
        st.markdown(f"- Features: **25**")
        st.markdown(f"- Cities: **{df_raw['q3_city'].nunique()}**")
        interested_pct = (df_raw['target_interested'] == 'Interested').mean() * 100
        st.markdown(f"- Interest rate: **{interested_pct:.1f}%**")
        st.markdown("---")
        st.caption("LocalStock v2.0 · Built with Streamlit")

    # ── Page routing ──
    if selected_page == "overview":
        import page_overview
        page_overview.render(df_raw, df_enc)

    elif selected_page == "explorer":
        import page_explorer
        page_explorer.render(df_raw, df_enc)

    elif selected_page == "clustering":
        import page_clustering
        page_clustering.render(df_raw, df_enc)

    elif selected_page == "association":
        import page_association
        page_association.render(df_raw, df_enc)

    elif selected_page == "classification":
        import page_classification
        page_classification.render(df_raw, df_enc)

    elif selected_page == "regression":
        import page_regression
        page_regression.render(df_raw, df_enc)

    elif selected_page == "city":
        import page_city_targeting
        page_city_targeting.render(df_raw, df_enc)

    elif selected_page == "insights":
        import page_insights
        page_insights.render(df_raw, df_enc)

    elif selected_page == "upload":
        import page_upload_predict
        page_upload_predict.render(df_raw, df_enc)


if __name__ == "__main__":
    main()
