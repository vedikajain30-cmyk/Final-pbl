import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from data_utils import FEATURE_LABELS, get_feature_matrix, FEATURE_COLS


def render(df_raw, df_enc):
    st.markdown("## 📈 Deep Insights")
    st.markdown("*Correlation analysis, feature relationships, and segment comparison*")

    tab1, tab2, tab3 = st.tabs(["🔥 Correlation Heatmap", "📊 Compare Two Groups", "🎯 Interest Drivers"])

    # ── Tab 1: Correlation Heatmap ──
    with tab1:
        st.markdown("### Feature Correlation Heatmap")
        st.caption("Pearson correlation between encoded survey features. Hover for exact values.")

        X, available = get_feature_matrix(df_enc)
        corr = X.corr().round(2)
        friendly_labels = [FEATURE_LABELS.get(c, c) for c in available]
        corr.index = friendly_labels
        corr.columns = friendly_labels

        fig = go.Figure(go.Heatmap(
            z=corr.values,
            x=corr.columns.tolist(),
            y=corr.index.tolist(),
            colorscale='RdBu',
            zmid=0,
            zmin=-1, zmax=1,
            text=corr.values.round(2),
            texttemplate='%{text}',
            textfont=dict(size=8),
            colorbar=dict(title='r')
        ))
        fig.update_layout(
            height=650,
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(tickangle=-45, tickfont=dict(size=10)),
            yaxis=dict(tickfont=dict(size=10)),
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig, use_container_width=True)

        # Top correlated pairs
        st.markdown("#### Strongest Correlations")
        pairs = []
        for i in range(len(corr.columns)):
            for j in range(i+1, len(corr.columns)):
                pairs.append({
                    'Feature A': corr.columns[i],
                    'Feature B': corr.columns[j],
                    'Correlation': corr.iloc[i, j]
                })
        pairs_df = pd.DataFrame(pairs).sort_values('Correlation', key=abs, ascending=False).head(10)
        pairs_df['Correlation'] = pairs_df['Correlation'].apply(lambda x: f"{x:.3f}")
        st.dataframe(pairs_df, use_container_width=True, hide_index=True)

    # ── Tab 2: Compare Two Groups ──
    with tab2:
        st.markdown("### Compare Two Segments Side-by-Side")
        st.caption("Pick a variable to split on and compare key metrics across two groups.")

        split_options = {
            'Interest Status': 'target_interested',
            'Gender': 'q2_gender',
            'Income Pattern': 'q6_income_pattern',
            'Udhaar Usage': 'q12_udhaar',
            'Online Shopping': 'q15_online_shopping',
            'App Willingness': 'q24_app_willingness',
        }
        split_col = st.selectbox("Split by", list(split_options.keys()))
        raw_col = split_options[split_col]

        groups = df_raw[raw_col].dropna().unique()
        if len(groups) < 2:
            st.info("Not enough distinct groups in this column.")
        else:
            g1, g2 = st.columns(2)
            with g1:
                grp_a = st.selectbox("Group A", groups, index=0)
            with g2:
                grp_b = st.selectbox("Group B", groups, index=min(1, len(groups)-1))

            df_a = df_raw[df_raw[raw_col] == grp_a]
            df_b = df_raw[df_raw[raw_col] == grp_b]

            metrics = {
                'Interest Rate (%)': lambda d: (d['target_interested'] == 'Interested').mean() * 100,
                'UPI Usage (%)': lambda d: d['q13_payment_method'].str.contains('UPI|digital', case=False, na=False).mean() * 100,
                'App Willingness (%)': lambda d: d['q24_app_willingness'].isin(['Yes definitely', 'Maybe if offers are good']).mean() * 100,
                'Uses Udhaar (%)': lambda d: (d['q12_udhaar'] != 'No udhaar').mean() * 100,
                'Avg Spend Band': lambda d: d['q11_monthly_spend'].map({
                    'Below 500': 1, '500-1500': 2, '1500-3000': 3,
                    '3000-6000': 4, '6000-10000': 5, 'Above 10000': 6}).mean(),
                'Avg Shop Freq': lambda d: d['q9_shop_frequency'].map({
                    'Daily': 6, '3-4 times a week': 5, 'Once a week': 4,
                    'Once a fortnight': 3, 'Once a month': 2, 'Rarely': 1}).mean(),
            }

            rows = []
            for metric_name, fn in metrics.items():
                rows.append({
                    'Metric': metric_name,
                    grp_a: round(fn(df_a), 2),
                    grp_b: round(fn(df_b), 2),
                })
            cmp_df = pd.DataFrame(rows)
            cmp_df['Δ (A−B)'] = (cmp_df[grp_a] - cmp_df[grp_b]).round(2)

            st.dataframe(cmp_df, use_container_width=True, hide_index=True)

            # Bar comparison
            melted = cmp_df.melt(id_vars='Metric', value_vars=[grp_a, grp_b],
                                  var_name='Group', value_name='Value')
            fig = px.bar(melted, x='Metric', y='Value', color='Group',
                         barmode='group',
                         color_discrete_sequence=['#2563eb', '#16a34a'],
                         title=f'Metric Comparison: {grp_a} vs {grp_b}')
            fig.update_layout(height=380, margin=dict(l=10, r=10, t=40, b=10),
                               xaxis_tickangle=-20,
                               plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)

    # ── Tab 3: Interest Drivers ──
    with tab3:
        st.markdown("### What Drives Platform Interest?")
        st.caption("Average encoded value for each feature, split by Interested vs Not Interested respondents.")

        X, available = get_feature_matrix(df_enc)
        y = df_enc['target_enc'].fillna(0).astype(int)
        df_feat = X.copy()
        df_feat['label'] = y.values

        interested = df_feat[df_feat['label'] == 1][available].mean()
        not_interested = df_feat[df_feat['label'] == 0][available].mean()

        driver_df = pd.DataFrame({
            'Feature': [FEATURE_LABELS.get(c, c) for c in available],
            'Interested': interested.values,
            'Not Interested': not_interested.values
        })
        driver_df['Diff (Int − Not)'] = driver_df['Interested'] - driver_df['Not Interested']
        driver_df = driver_df.sort_values('Diff (Int − Not)', ascending=False)

        fig = go.Figure()
        fig.add_trace(go.Bar(
            name='Interested',
            x=driver_df['Feature'],
            y=driver_df['Interested'],
            marker_color='#2563eb'
        ))
        fig.add_trace(go.Bar(
            name='Not Interested',
            x=driver_df['Feature'],
            y=driver_df['Not Interested'],
            marker_color='#e2e8f0'
        ))
        fig.update_layout(
            barmode='group', height=420,
            title='Avg Feature Values: Interested vs Not Interested',
            xaxis_tickangle=-40,
            legend=dict(orientation='h', y=-0.25),
            margin=dict(l=10, r=10, t=40, b=10),
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig, use_container_width=True)

        # Top differentiators
        st.markdown("#### Top Differentiating Features")
        top_diff = driver_df[['Feature', 'Interested', 'Not Interested', 'Diff (Int − Not)']].copy()
        top_diff = top_diff.round(3)
        st.dataframe(top_diff, use_container_width=True, hide_index=True)
