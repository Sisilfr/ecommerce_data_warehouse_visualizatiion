import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression

from utils.data_loader import load_data
from utils.insights import (
    calculate_churn_risk,
    calculate_discount_roi,
    generate_headline_insight,
    generate_summary_insights
)

# 1. Page Configuration
st.set_page_config(
    page_title="Marketing & Customer Retention Dashboard",
    page_icon="🛍️",
    layout="wide"
)

# 2. Inject Custom CSS for Premium Dark Theme Aesthetics
st.markdown("""
<style>
    /* Main Background & Container styling */
    .main {
        background-color: #0A0E17;
    }
    
    /* Header & Branding Styling */
    .header-container {
        padding: 1.5rem;
        background: linear-gradient(135deg, #161B26 0%, #0A0E17 100%);
        border-bottom: 2px solid rgba(255, 90, 95, 0.2);
        border-radius: 8px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.4);
    }
    .main-title {
        color: #FF5A5F;
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.5);
    }
    .subtitle {
        color: #94A3B8;
        font-size: 1.0rem;
        margin-top: 0.3rem;
    }
    
    /* Glassmorphism Metric Cards */
    .metric-card {
        background: rgba(22, 27, 38, 0.85);
        border: 1px solid rgba(255, 90, 95, 0.15);
        border-radius: 12px;
        padding: 1.2rem;
        text-align: center;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-4px);
        border-color: rgba(255, 90, 95, 0.4);
        box-shadow: 0 12px 40px 0 rgba(255, 90, 95, 0.1);
    }
    .metric-label {
        font-size: 0.8rem;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        margin-bottom: 0.4rem;
        font-weight: 600;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.2rem;
    }
    .metric-sub {
        font-size: 0.75rem;
        color: #FF5A5F;
        font-weight: 500;
    }
    
    /* Strategic Recommendation Box */
    .rec-box {
        background-color: #161B26;
        border-left: 4px solid #FF5A5F;
        padding: 1rem;
        border-radius: 0px 8px 8px 0px;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.15);
        transition: transform 0.2s ease;
    }
    .rec-box:hover {
        transform: scale(1.01);
    }
    .rec-title {
        font-weight: 700;
        color: #F1F5F9;
        margin-bottom: 0.3rem;
        font-size: 0.95rem;
    }
    .rec-body {
        color: #94A3B8;
        font-size: 0.85rem;
        line-height: 1.4;
    }
</style>
""", unsafe_allow_html=True)

# 3. Load Data
try:
    df_raw = load_data()
except Exception as e:
    st.error(f"Gagal memuat data: {str(e)}")
    st.stop()

# 4. Header Section
st.markdown("""
<div class="header-container">
    <h1 class="main-title">🛍️ Customer Shopping Behavior Insights</h1>
    <div class="subtitle">Divisi Marketing & Customer Retention — Cakrawala University</div>
</div>
""", unsafe_allow_html=True)

# 5. Sidebar Navigation & Global Filters
st.sidebar.markdown("### 🔍 Filter Global")

# Multiselect filters with defaults as all unique values
all_categories = sorted(df_raw['Category'].unique())
selected_categories = st.sidebar.multiselect("Kategori Produk", options=all_categories, default=all_categories)

all_seasons = sorted(df_raw['Season'].unique())
selected_seasons = st.sidebar.multiselect("Musim", options=all_seasons, default=all_seasons)

all_genders = sorted(df_raw['Gender'].unique())
selected_genders = st.sidebar.multiselect("Gender", options=all_genders, default=all_genders)

all_locations = sorted(df_raw['Location'].unique())
selected_locations = st.sidebar.multiselect("Lokasi (State)", options=all_locations, default=all_locations)

all_payments = sorted(df_raw['Payment Method'].unique())
selected_payments = st.sidebar.multiselect("Metode Pembayaran", options=all_payments, default=all_payments)

all_subs = sorted(df_raw['Subscription Status'].unique())
selected_subs = st.sidebar.multiselect("Status Langganan", options=all_subs, default=all_subs)

# Apply filters
df_filtered = df_raw.copy()
if selected_categories:
    df_filtered = df_filtered[df_filtered['Category'].isin(selected_categories)]
if selected_seasons:
    df_filtered = df_filtered[df_filtered['Season'].isin(selected_seasons)]
if selected_genders:
    df_filtered = df_filtered[df_filtered['Gender'].isin(selected_genders)]
if selected_locations:
    df_filtered = df_filtered[df_filtered['Location'].isin(selected_locations)]
if selected_payments:
    df_filtered = df_filtered[df_filtered['Payment Method'].isin(selected_payments)]
if selected_subs:
    df_filtered = df_filtered[df_filtered['Subscription Status'].isin(selected_subs)]

# Check if filter results are empty
if len(df_filtered) == 0:
    st.warning("⚠️ Tidak ada data untuk kombinasi filter ini. Silakan sesuaikan pilihan filter Anda di sidebar.")
    st.stop()

# 6. Initialize Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Executive Overview",
    "👥 Perilaku & Segmentasi",
    "💰 Revenue & Promo",
    "🎯 Churn & ROI Scoring",
    "🧠 Kesimpulan & Proyeksi"
])

# ----------------- TAB 1: EXECUTIVE OVERVIEW -----------------
with tab1:
    # A. Headline Insight (Dynamic Sentence)
    headline_text = generate_headline_insight(df_filtered)
    st.markdown(f"""
    <div class="rec-box" style="border-left-color: #FF5A5F; background-color: #1A1F2C; margin-bottom: 1.5rem;">
        <span style="font-size: 1.1rem; vertical-align: middle;">💡</span> 
        <strong style="color: #FF5A5F; font-size: 1rem;">Headline Insight:</strong> 
        <span style="color: #E2E8F0; font-size: 0.95rem;">{headline_text}</span>
    </div>
    """, unsafe_allow_html=True)
    
    # B. KPI Cards (Executive Summary Metrics)
    total_rev = df_filtered['Purchase Amount (USD)'].sum()
    total_tx = len(df_filtered)
    aov = df_filtered['Purchase Amount (USD)'].mean()
    avg_rating = df_filtered['Review Rating'].mean()
    
    sub_count = len(df_filtered[df_filtered['Subscription Status'] == 'Yes'])
    sub_pct = (sub_count / total_tx) * 100 if total_tx > 0 else 0
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Revenue</div>
            <div class="metric-value">${total_rev:,.0f}</div>
            <div class="metric-sub">Kumulatif Penjualan</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Transaksi</div>
            <div class="metric-value">{total_tx:,}</div>
            <div class="metric-sub">Porsi Pembelian</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Avg Order Value</div>
            <div class="metric-value">${aov:,.2f}</div>
            <div class="metric-sub">AOV per Transaksi</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Avg Review Rating</div>
            <div class="metric-value">{avg_rating:.2f}★</div>
            <div class="metric-sub">Skala Kepuasan 1-5</div>
        </div>
        """, unsafe_allow_html=True)
    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Subscription Rate</div>
            <div class="metric-value">{sub_pct:.1f}%</div>
            <div class="metric-sub">Rasio Pelanggan Aktif</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # C. Revenue Trend per Season
    season_rev = df_filtered.groupby('Season')['Purchase Amount (USD)'].sum().reset_index()
    # Sort seasons chronologically for logical visual flow
    season_order = {'Spring': 0, 'Summer': 1, 'Fall': 2, 'Winter': 3}
    season_rev['order'] = season_rev['Season'].map(season_order)
    season_rev = season_rev.sort_values('order').drop(columns='order')
    
    fig_season = px.bar(
        season_rev,
        x='Season',
        y='Purchase Amount (USD)',
        title="Revenue Trend per Season (Musim)",
        color='Season',
        color_discrete_sequence=['#FFB703', '#8ECAE6', '#FB8500', '#219EBC'],
        text_auto='.3s'
    )
    fig_season.update_layout(
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis_title="Musim",
        yaxis_title="Revenue ($)",
        showlegend=False
    )
    st.plotly_chart(fig_season, use_container_width=True)

# ----------------- TAB 2: PERILAKU & SEGMENTASI -----------------
with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        # Donut Chart - Category Distribution
        cat_counts = df_filtered['Category'].value_counts().reset_index()
        cat_counts.columns = ['Category', 'Transactions']
        fig_donut = px.pie(
            cat_counts,
            names='Category',
            values='Transactions',
            hole=0.4,
            title="Distribusi Transaksi per Kategori Produk",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_donut.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig_donut, use_container_width=True)
        
    with col2:
        # Grouped Bar Chart - AOV by Gender x Category
        aov_gender_cat = df_filtered.groupby(['Category', 'Gender'])['Purchase Amount (USD)'].mean().reset_index()
        fig_gender_cat = px.bar(
            aov_gender_cat,
            x='Category',
            y='Purchase Amount (USD)',
            color='Gender',
            barmode='group',
            title="AOV berdasarkan Gender x Kategori Produk",
            color_discrete_sequence=['#FF5A5F', '#457B9D'],
            text_auto='.1f'
        )
        fig_gender_cat.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Kategori",
            yaxis_title="Rata-rata Pembelian ($)"
        )
        st.plotly_chart(fig_gender_cat, use_container_width=True)
        
    st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    col3, col4 = st.columns(2)
    
    with col3:
        # Scatter Plot with Trendline - Age vs Purchase Amount
        fig_scatter = px.scatter(
            df_filtered,
            x='Age',
            y='Purchase Amount (USD)',
            color='Category',
            trendline='ols',
            title="Pola Usia vs Jumlah Pembelian (Age vs Purchase Amount)",
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        fig_scatter.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
    with col4:
        # Cross-tab Heatmap - Subscription Status vs Purchase Frequency
        crosstab_raw = pd.crosstab(df_filtered['Subscription Status'], df_filtered['Frequency of Purchases'])
        
        # Sort columns to make logical sequence if possible
        freq_order = ['Weekly', 'Bi-Weekly', 'Monthly', 'Every 3 Months', 'Quarterly', 'Annually']
        existing_cols = [f for f in freq_order if f in crosstab_raw.columns]
        crosstab_raw = crosstab_raw[existing_cols]
        
        fig_heat = px.imshow(
            crosstab_raw,
            labels=dict(x="Frekuensi Pembelian", y="Status Langganan", color="Customer"),
            x=crosstab_raw.columns,
            y=crosstab_raw.index,
            title="Loyalty Grid: Status Langganan vs Frekuensi Pembelian",
            color_continuous_scale='RdPu',
            text_auto=True
        )
        fig_heat.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig_heat, use_container_width=True)

# ----------------- TAB 3: REVENUE & PROMO -----------------
with tab3:
    col1, col2 = st.columns(2)
    
    with col1:
        # Bar Chart Descending - Revenue per Payment Method
        pay_rev = df_filtered.groupby('Payment Method')['Purchase Amount (USD)'].sum().reset_index()
        pay_rev = pay_rev.sort_values(by='Purchase Amount (USD)', ascending=False)
        fig_pay = px.bar(
            pay_rev,
            x='Payment Method',
            y='Purchase Amount (USD)',
            title="Porsi Revenue per Metode Pembayaran",
            color='Payment Method',
            color_discrete_sequence=px.colors.sequential.Agsunset,
            text_auto='.3s'
        )
        fig_pay.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Metode Pembayaran",
            yaxis_title="Total Penjualan ($)",
            showlegend=False
        )
        st.plotly_chart(fig_pay, use_container_width=True)
        
    with col2:
        # Grouped Bar Chart - AOV by Discount (Yes vs No)
        aov_disc = df_filtered.groupby(['Category', 'Discount Applied'])['Purchase Amount (USD)'].mean().reset_index()
        fig_disc = px.bar(
            aov_disc,
            x='Category',
            y='Purchase Amount (USD)',
            color='Discount Applied',
            barmode='group',
            title="Dampak Diskon terhadap AOV per Kategori Produk",
            color_discrete_sequence=['#94A3B8', '#FF5A5F'],
            text_auto='.1f'
        )
        fig_disc.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Kategori Produk",
            yaxis_title="Rata-rata Pembelian ($)"
        )
        st.plotly_chart(fig_disc, use_container_width=True)
        
    st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    col3, col4 = st.columns(2)
    
    with col3:
        # Shipping Type vs Avg Review Rating
        ship_rate = df_filtered.groupby('Shipping Type')['Review Rating'].mean().reset_index()
        ship_rate = ship_rate.sort_values('Review Rating', ascending=False)
        fig_ship = px.bar(
            ship_rate,
            x='Shipping Type',
            y='Review Rating',
            title="Rata-rata Rating Ulasan berdasarkan Tipe Pengiriman (SLA)",
            color='Review Rating',
            color_continuous_scale='Sunsetdark',
            text_auto='.2f'
        )
        fig_ship.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Tipe Pengiriman",
            yaxis_title="Avg Rating Ulasan"
        )
        st.plotly_chart(fig_ship, use_container_width=True)
        
    with col4:
        # Revenue per Location (Top 10 States)
        loc_rev = df_filtered.groupby('Location')['Purchase Amount (USD)'].sum().reset_index()
        loc_rev = loc_rev.sort_values('Purchase Amount (USD)', ascending=False).head(10)
        fig_loc = px.bar(
            loc_rev,
            y='Location',
            x='Purchase Amount (USD)',
            orientation='h',
            title="Top 10 Lokasi Wilayah (State) Kontributor Revenue Terbesar",
            color='Purchase Amount (USD)',
            color_continuous_scale='Viridis',
            text_auto='.3s'
        )
        fig_loc.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            yaxis_title="Lokasi (State)",
            xaxis_title="Total Revenue ($)"
        )
        # Invert y-axis to list highest on top
        fig_loc.update_yaxes(autorange="reversed")
        st.plotly_chart(fig_loc, use_container_width=True)

# ----------------- TAB 4: CHURN & ROI SCORING -----------------
with tab4:
    # A. Churn Risk Scoring
    st.subheader("🎯 Customer Churn Risk Analysis")
    df_risk = calculate_churn_risk(df_filtered)
    
    risk_summary = df_risk['risk_tier'].value_counts().reset_index()
    risk_summary.columns = ['Risk Tier', 'Count']
    risk_summary['Percentage'] = (risk_summary['Count'] / len(df_risk)) * 100
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("<div style='padding-top:1rem;'></div>", unsafe_allow_html=True)
        for index, row in risk_summary.iterrows():
            tier = row['Risk Tier']
            cnt = row['Count']
            pct = row['Percentage']
            
            if tier == 'High Risk':
                st.error(f"🔴 **{tier}**: {cnt:,} Customer ({pct:.1f}%) — Butuh tindakan retensi segera!")
            elif tier == 'Medium Risk':
                st.warning(f"🟡 **{tier}**: {cnt:,} Customer ({pct:.1f}%) — Perlu diawasi/diberi campaign bundling.")
            else:
                st.success(f"🟢 **{tier}**: {cnt:,} Customer ({pct:.1f}%) — Loyal & aktif.")
                
        # Top-N Customer High Risk Table
        st.markdown("<br>**Daftar 10 Customer Prioritas Retensi (High Risk Churn):**", unsafe_allow_html=True)
        df_high_risk = df_risk[df_risk['risk_tier'] == 'High Risk'].sort_values('risk_points', ascending=False)
        if not df_high_risk.empty:
            display_cols = ['Customer ID', 'Age', 'Gender', 'Category', 'Previous Purchases', 'Review Rating', 'risk_points']
            st.dataframe(
                df_high_risk[display_cols].head(10).rename(columns={
                    'risk_points': 'Skor Risiko',
                    'Category': 'Kategori Terakhir',
                    'Previous Purchases': 'Transaksi Sebelumnya',
                    'Review Rating': 'Rating Ulasan'
                }),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Tidak ada customer berkategori High Risk pada filter saat ini.")
            
    with col2:
        fig_risk_pie = px.pie(
            risk_summary,
            names='Risk Tier',
            values='Count',
            title="Distribusi Churn Risk Tier",
            color='Risk Tier',
            color_discrete_map={
                'High Risk': '#EF4444',
                'Medium Risk': '#F59E0B',
                'Low Risk': '#10B981'
            }
        )
        fig_risk_pie.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig_risk_pie, use_container_width=True)

    st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    
    # B. Discount ROI Table
    st.subheader("📊 Analisis Keefektifan Diskon (Discount ROI) per Kategori")
    roi_df = calculate_discount_roi(df_filtered)
    
    if not roi_df.empty:
        # Prettify DataFrame columns
        roi_display = roi_df.copy()
        roi_display['AOV (With Discount)'] = roi_display['AOV (With Discount)'].map('${:,.2f}'.format)
        roi_display['AOV (No Discount)'] = roi_display['AOV (No Discount)'].map('${:,.2f}'.format)
        roi_display['AOV Uplift ($)'] = roi_display['AOV Uplift ($)'].map('${:,.2f}'.format)
        roi_display['AOV Uplift (%)'] = roi_display['AOV Uplift (%)'].map('{:,.1f}%'.format)
        
        st.dataframe(
            roi_display[['Category', 'AOV (With Discount)', 'AOV (No Discount)', 'AOV Uplift ($)', 'AOV Uplift (%)', 'Tx (With Discount)', 'Tx (No Discount)', 'Recommendation']],
            use_container_width=True,
            hide_index=True
        )
        
        st.markdown("**Rekomendasi Alokasi Anggaran Diskon Khusus Marketing:**", unsafe_allow_html=True)
        for index, row in roi_df.iterrows():
            cat = row['Category']
            uplift_pct = row['AOV Uplift (%)']
            rec = row['Recommendation']
            
            if row['Status'] == 'success':
                st.success(f"🟢 **{cat}**: {rec} — Terjadi kenaikan AOV sebesar {uplift_pct:.1f}%")
            elif row['Status'] == 'warning':
                st.warning(f"🟡 **{cat}**: {rec} — Kenaikan AOV tidak signifikan ({uplift_pct:.1f}%)")
            else:
                st.error(f"🔴 **{cat}**: {rec} — AOV justru menyusut sebesar {uplift_pct:.1f}%")
    else:
        st.info("Data ROI tidak tersedia untuk filter saat ini.")

# ----------------- TAB 5: KESIMPULAN & PROYEKSI -----------------
with tab5:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("🧠 Poin Ringkasan & Rekomendasi Strategis")
        insights_list = generate_summary_insights(df_filtered)
        if insights_list:
            for idx, item in enumerate(insights_list):
                st.markdown(f"""
                <div class="rec-box">
                    <div class="rec-title">Temuan {idx+1}: {item['finding']}</div>
                    <div class="rec-body">💡 <strong>Rekomendasi:</strong> {item['recommendation']}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Poin insight tidak tersedia.")
            
    with col2:
        st.subheader("🔮 Simulasi Dampak Promosi terhadap AOV")
        st.write("Sesuaikan slider di bawah untuk menyimulasikan peningkatan atau penurunan alokasi kupon diskon di platform:")
        
        adj_pct = st.slider(
            "Sesuaikan Alokasi Diskon (%)",
            min_value=-50,
            max_value=50,
            value=0,
            step=5,
            help="Menambah/mengurangi proporsi transaksi yang diberikan diskon secara keseluruhan."
        )
        
        # Prepare Data for linear regression using scikit-learn
        df_reg = df_filtered.copy()
        df_reg['Discount_Numeric'] = df_reg['Discount Applied'].apply(lambda x: 1 if x == 'Yes' else 0)
        df_reg = df_reg.dropna(subset=['Discount_Numeric', 'Purchase Amount (USD)'])
        
        X = df_reg[['Discount_Numeric']]
        y = df_reg['Purchase Amount (USD)']
        
        reg_model = LinearRegression()
        reg_model.fit(X, y)
        
        baseline_aov = reg_model.intercept_
        discount_coef = reg_model.coef_[0]
        
        # Current baseline discount rate (mean)
        curr_discount_rate = df_reg['Discount_Numeric'].mean()
        new_discount_rate = curr_discount_rate * (1 + adj_pct / 100.0)
        new_discount_rate = max(0.0, min(1.0, new_discount_rate))  # Bound between 0 and 1
        
        # Projected AOV using the linear model coefficients
        projected_aov = baseline_aov + (discount_coef * new_discount_rate)
        current_aov = df_reg['Purchase Amount (USD)'].mean()
        aov_change = projected_aov - current_aov
        
        # Render metrics side-by-side
        sub_col1, sub_col2 = st.columns(2)
        with sub_col1:
            st.metric(
                label="Proporsi Diskon Baru",
                value=f"{new_discount_rate*100:.1f}%",
                delta=f"{new_discount_rate*100 - curr_discount_rate*100:+.1f}%"
            )
        with sub_col2:
            st.metric(
                label="Proyeksi AOV Baru",
                value=f"${projected_aov:.2f}",
                delta=f"${aov_change:+.2f} ({aov_change/current_aov*100:+.2f}%)"
            )
            
        # Linear Regression Math Details
        with st.expander("🔬 Detail Formula Regresi Linear"):
            st.code(f"""
AOV_Projected = Baseline_AOV + (Discount_Effect * New_Discount_Rate)

Dimana:
- Baseline AOV (Tanpa Diskon) = ${baseline_aov:.2f}
- Efek Diskon terhadap AOV    = ${discount_coef:+.2f}
- Rasio Penggunaan Diskon     = {new_discount_rate*100:.1f}%
            """)
            
        st.markdown("""
        <div style="font-size: 0.75rem; color: #64748B; padding-top: 1rem; border-top: 1px solid rgba(255,255,255,0.05);">
            ⚠️ <em>Estimasi ilustratif berdasarkan pola historis linear. Perilaku customer asli dapat bervariasi bergantung pada jenis program promosi lainnya.</em>
        </div>
        """, unsafe_allow_html=True)
