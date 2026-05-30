import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from data_utils import CATEGORIES_LIST


def render(df_raw, df_enc):
    st.markdown("## 🔍 Data Explorer")
    st.markdown("*Filter and slice the survey data interactively — build your own segment view*")

    # ── Sidebar-style filters in an expander ──
    with st.expander("🎛️ Apply Filters", expanded=True):
        fc1, fc2, fc3, fc4 = st.columns(4)

        with fc1:
            cities = sorted(df_raw['q3_city'].dropna().unique().tolist())
            sel_cities = st.multiselect("City", cities, default=cities)

        with fc2:
            genders = sorted(df_raw['q2_gender'].dropna().unique().tolist())
            sel_genders = st.multiselect("Gender", genders, default=genders)

        with fc3:
            age_order = ['Under 18', '18-25', '26-35', '36-45', '46-55', '56 and above']
            age_opts = [a for a in age_order if a in df_raw['q1_age_group'].values]
            sel_ages = st.multiselect("Age Group", age_opts, default=age_opts)

        with fc4:
            inc_order = ['Below 10000', '10000-20000', '20000-35000', '35000-60000', 'Above 60000']
            inc_opts = [i for i in inc_order if i in df_raw['q5_income_range'].values]
            sel_inc = st.multiselect("Income Range", inc_opts, default=inc_opts)

        fc5, fc6, fc7, fc8 = st.columns(4)
        with fc5:
            occs = sorted(df_raw['q4_occupation'].dropna().unique().tolist())
            sel_occ = st.multiselect("Occupation", occs, default=occs)
        with fc6:
            interest_opts = df_raw['target_interested'].dropna().unique().tolist()
            sel_interest = st.multiselect("Interest Status", interest_opts, default=interest_opts)
        with fc7:
            pay_opts = sorted(df_raw['q13_payment_method'].dropna().unique().tolist())
            sel_pay = st.multiselect("Payment Method", pay_opts, default=pay_opts)
        with fc8:
            if 'persona_label' in df_raw.columns:
                persona_opts = sorted(df_raw['persona_label'].dropna().unique().tolist())
                sel_persona = st.multiselect("Persona", persona_opts, default=persona_opts)
            else:
                sel_persona = None

    # ── Apply filters ──
    mask = (
        df_raw['q3_city'].isin(sel_cities) &
        df_raw['q2_gender'].isin(sel_genders) &
        df_raw['q1_age_group'].isin(sel_ages) &
        df_raw['q4_occupation'].isin(sel_occ) &
        df_raw['target_interested'].isin(sel_interest) &
        df_raw['q13_payment_method'].isin(sel_pay)
    )
    if sel_inc:
        mask &= df_raw['q5_income_range'].isin(sel_inc)
    if sel_persona and 'persona_label' in df_raw.columns:
        mask &= df_raw['persona_label'].isin(sel_persona)

    filtered = df_raw[mask].copy()
    total_full = len(df_raw)
    total_filt = len(filtered)

    if total_filt == 0:
        st.warning("No respondents match the selected filters. Please widen your selection.")
        return

    # ── KPI row ──
    st.markdown("---")
    k1, k2, k3, k4, k5 = st.columns(5)
    int_rate = (filtered['target_interested'] == 'Interested').mean() * 100
    base_int_rate = (df_raw['target_interested'] == 'Interested').mean() * 100
    delta_int = int_rate - base_int_rate

    with k1:
        st.metric("Filtered Respondents", f"{total_filt:,}",
                  f"{total_filt/total_full*100:.1f}% of total")
    with k2:
        st.metric("Interest Rate", f"{int_rate:.1f}%",
                  f"{delta_int:+.1f}% vs overall")
    with k3:
        upi = filtered['q13_payment_method'].str.contains('UPI|digital', case=False, na=False).mean() * 100
        base_upi = df_raw['q13_payment_method'].str.contains('UPI|digital', case=False, na=False).mean() * 100
        st.metric("UPI / Digital %", f"{upi:.1f}%", f"{upi-base_upi:+.1f}% vs overall")
    with k4:
        app_will = filtered['q24_app_willingness'].isin(['Yes definitely', 'Maybe if offers are good']).mean() * 100
        base_app = df_raw['q24_app_willingness'].isin(['Yes definitely', 'Maybe if offers are good']).mean() * 100
        st.metric("App Willing %", f"{app_will:.1f}%", f"{app_will-base_app:+.1f}% vs overall")
    with k5:
        udhaar_pct = (filtered['q12_udhaar'] != 'No udhaar').mean() * 100
        base_udh = (df_raw['q12_udhaar'] != 'No udhaar').mean() * 100
        st.metric("Uses Udhaar %", f"{udhaar_pct:.1f}%", f"{udhaar_pct-base_udh:+.1f}% vs overall")

    st.markdown("---")

    # ── Charts row 1 ──
    c1, c2 = st.columns(2)
    with c1:
        occ_cnt = filtered['q4_occupation'].value_counts().reset_index()
        occ_cnt.columns = ['Occupation', 'Count']
        fig = px.bar(occ_cnt, x='Count', y='Occupation', orientation='h',
                     color='Count', color_continuous_scale='Blues',
                     title='Occupation Breakdown (filtered)')
        fig.update_layout(height=300, margin=dict(l=10, r=10, t=40, b=10),
                          coloraxis_showscale=False,
                          plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        spend_order = ['Below 500', '500-1500', '1500-3000', '3000-6000', '6000-10000', 'Above 10000']
        spend_cnt = filtered['q11_monthly_spend'].value_counts().reindex(
            [s for s in spend_order if s in filtered['q11_monthly_spend'].values]).fillna(0)
        fig2 = px.bar(x=spend_cnt.index, y=spend_cnt.values,
                      labels={'x': 'Spend Band', 'y': 'Count'},
                      color=spend_cnt.values, color_continuous_scale='Greens',
                      title='Monthly Spend Distribution (filtered)')
        fig2.update_layout(height=300, margin=dict(l=10, r=10, t=40, b=10),
                           coloraxis_showscale=False,
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig2, use_container_width=True)

    # ── Charts row 2 ──
    c3, c4 = st.columns(2)
    with c3:
        # Interest by age group
        age_int = filtered.groupby('q1_age_group').apply(
            lambda x: (x['target_interested'] == 'Interested').mean() * 100).reindex(
            [a for a in ['Under 18', '18-25', '26-35', '36-45', '46-55', '56 and above']
             if a in filtered['q1_age_group'].values]).fillna(0)
        fig3 = px.bar(x=age_int.index, y=age_int.values,
                      labels={'x': 'Age Group', 'y': 'Interest Rate (%)'},
                      color=age_int.values, color_continuous_scale='Purples',
                      title='Interest Rate by Age Group')
        fig3.update_layout(height=280, margin=dict(l=10, r=10, t=40, b=10),
                           coloraxis_showscale=False,
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig3, use_container_width=True)

    with c4:
        # Category penetration in filtered segment
        cat_data = {}
        for cat in CATEGORIES_LIST:
            kw = cat.split('/')[0].split('&')[0].strip()
            cnt = filtered['q16_categories_bought'].fillna('').str.contains(kw, case=False).sum()
            cat_data[cat] = round(cnt / total_filt * 100, 1)
        cat_df = pd.DataFrame(list(cat_data.items()), columns=['Category', 'Penetration %']).sort_values('Penetration %')
        fig4 = px.bar(cat_df, x='Penetration %', y='Category', orientation='h',
                      color='Penetration %', color_continuous_scale='Oranges',
                      title='Category Penetration in Filtered Segment (%)')
        fig4.update_layout(height=340, margin=dict(l=10, r=10, t=40, b=10),
                           coloraxis_showscale=False,
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig4, use_container_width=True)

    # ── Raw data preview ──
    st.markdown("### Filtered Data Preview")
    show_cols = ['respondent_id', 'q1_age_group', 'q2_gender', 'q3_city',
                 'q4_occupation', 'q5_income_range', 'q11_monthly_spend',
                 'q13_payment_method', 'target_interested', 'persona_label']
    show_cols = [c for c in show_cols if c in filtered.columns]

    st.dataframe(filtered[show_cols].reset_index(drop=True), use_container_width=True, height=300)

    # ── Download filtered data ──
    csv_out = filtered.to_csv(index=False)
    st.download_button(
        label="⬇️ Download Filtered Data as CSV",
        data=csv_out,
        file_name='localstock_filtered_segment.csv',
        mime='text/csv',
        type='primary'
    )
