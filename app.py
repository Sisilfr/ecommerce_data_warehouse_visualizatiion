import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression

import importlib
import utils.data_loader
import utils.insights
importlib.reload(utils.data_loader)
importlib.reload(utils.insights)

from utils.data_loader import load_data
from utils.insights import (
    calculate_churn_risk,
    calculate_discount_roi,
    generate_headline_insight,
    generate_summary_insights,
    add_sample_size_warning,
    get_sample_size_warning_text,
    check_discount_direction_conflict,
    check_payment_method_concentration,
    check_location_concentration,
    generate_cross_division_summary,
    check_subscription_effectiveness
)

# 1. Page Configuration
st.set_page_config(
    page_title="Customer Shopping Behavior Insights Dashboard",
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

def norm_val(val, val_min, val_max):
    if val_max == val_min:
        return 0.5
    return (val - val_min) / (val_max - val_min)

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
    <div class="subtitle">Multi-Stakeholder Insights Dashboard (Marketing, Sales, Inventory, CS, Management) — Cakrawala University</div>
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
tab_exec, tab_marketing, tab_sales, tab_inventory, tab_cs, tab_mgmt = st.tabs([
    "📈 Executive Summary",
    "📣 Marketing & Segmentasi",
    "💼 Sales Performance",
    "📦 Inventory Planning",
    "🎧 Customer Service & Retensi",
    "🧭 Management Strategic View"
])

# ----------------- TAB 1: EXECUTIVE OVERVIEW -----------------
with tab_exec:
    # A. Headline Insight (Dynamic Sentence)
    headline_text = generate_headline_insight(df_filtered)
    st.markdown(f"""
    <div class="rec-box" style="border-left-color: #F1F5F9; background-color: #1A1F2C; margin-bottom: 1.5rem;">
        <span style="font-size: 1.1rem; vertical-align: middle;">💡</span> 
        <strong style="color: #F1F5F9; font-size: 1rem;">Headline Insight:</strong> 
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
            <div class="metric-sub">Rasio Pelanggan Langganan</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Ringkasan Lintas Divisi
    st.markdown("### 🧭 Ringkasan Lintas Divisi")
    exec_summary = generate_cross_division_summary(df_filtered)
    for row in exec_summary:
        st.markdown(f"**{row['division']}**: {row['one_liner']}")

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
    st.caption("📈 **Rencana Tindak Lanjut:** Persiapkan campaign promosi bertema Fall/Winter di kuartal akhir karena secara historis musim gugur dan musim dingin menunjukkan kontribusi revenue terbesar.")

# ----------------- TAB 2: MARKETING & SEGMENTASI -----------------
with tab_marketing:
    st.markdown("### <span style='color: #FF5A5F;'>📣 Marketing & Segmentasi Dashboard</span>", unsafe_allow_html=True)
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
        st.caption("📊 **Insight:** Distribusi transaksi per kategori produk relatif berimbang, menunjukkan tidak ada kategori tunggal yang memonopoli penjualan.")
        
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
        # Sample size warning
        warning_text = get_sample_size_warning_text(df_filtered, ['Category', 'Gender'])
        if warning_text:
            st.caption(warning_text)
        else:
            st.caption("ℹ️ Semua kombinasi Gender x Kategori memiliki sampel yang memadai (n>=30).")
        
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
        st.caption("👵 **Insight:** Kemiringan garis tren (OLS) yang datar menunjukkan tidak ada korelasi kuat antara usia customer dan jumlah pembelian mereka.")
        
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
        # Subscription effectiveness caption
        st.caption(check_subscription_effectiveness(df_filtered))

    st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    col5, col6 = st.columns(2)
    
    with col5:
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
        fig_loc.update_yaxes(autorange="reversed")
        st.plotly_chart(fig_loc, use_container_width=True)
        
    with col6:
        st.markdown("#### 🗺️ Konsentrasi Geografis Penjualan")
        _, loc_text = check_location_concentration(df_filtered)
        st.markdown(f"""
        <div class="rec-box" style="border-left-color: #FF5A5F;">
            <div class="rec-title">Key Insight Regional</div>
            <div class="rec-body">{loc_text}</div>
        </div>
        """, unsafe_allow_html=True)
        st.caption("📍 **Rencana Tindak Lanjut:** Salurkan anggaran iklan digital regional secara tertarget ke wilayah kontributor tertinggi untuk mempertahankan dominasi pasar.")

# ----------------- TAB 3: SALES PERFORMANCE -----------------
with tab_sales:
    st.markdown("### <span style='color: #3B82F6;'>💼 Sales Performance Dashboard</span>", unsafe_allow_html=True)
    
    # Highlight Electronics & Sales Insight
    total_tx = len(df_filtered)
    elec_df = df_filtered[df_filtered['Category'] == 'Electronics']
    elec_tx = len(elec_df)
    elec_pct = (elec_tx / total_tx) * 100 if total_tx > 0 else 0
    overall_aov = df_filtered['Purchase Amount (USD)'].mean()
    
    if elec_tx > 0:
        elec_aov = elec_df['Purchase Amount (USD)'].mean()
        elec_insight = f"Memiliki volume transaksi rendah (**{elec_pct:.2f}%** dari total transaksi) namun AOV sangat tinggi yaitu **${elec_aov:.2f}** (vs AOV rata-rata keseluruhan **${overall_aov:.2f}**). Ini merupakan kategori premium bervolume rendah — fokuskan sales effort pada peningkatan closing rate/conversion, bukan sekadar menaikkan volume traffic."
    else:
        elec_insight = "Kategori Electronics tidak ditemukan dalam data terfilter."
        
    st.markdown(f"""
    <div class="rec-box" style="border-left-color: #3B82F6;">
        <div class="rec-title">💡 Insight Sales Utama: Kategori Premium Electronics</div>
        <div class="rec-body">{elec_insight}</div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Tren jumlah transaksi per kategori per season
        tx_by_cat_season = df_filtered.groupby(['Season','Category']).size().reset_index(name='Transactions')
        season_order = {'Spring': 0, 'Summer': 1, 'Fall': 2, 'Winter': 3}
        tx_by_cat_season['order'] = tx_by_cat_season['Season'].map(season_order)
        tx_by_cat_season = tx_by_cat_season.sort_values(['order', 'Category']).drop(columns='order')
        
        fig_tx_trend = px.line(
            tx_by_cat_season, 
            x='Season', 
            y='Transactions', 
            color='Category', 
            markers=True,
            title="Tren Volume Transaksi per Kategori & Musim",
            color_discrete_sequence=px.colors.qualitative.Set1
        )
        fig_tx_trend.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Musim",
            yaxis_title="Jumlah Transaksi"
        )
        st.plotly_chart(fig_tx_trend, use_container_width=True)
        st.caption("📈 **Volume vs Revenue:** Mengukur volume transaksi per musim membantu sales forecasting untuk mengantisipasi demand puncak.")
        
    with col2:
        # Bar Chart Descending - Revenue per Payment Method (Moved from tab3 old)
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
        # Sample size warning & payment concentration insight
        warning_pay = get_sample_size_warning_text(df_filtered, ['Payment Method'])
        if warning_pay:
            st.caption(warning_pay)
        st.caption(check_payment_method_concentration(df_filtered))
        
    st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    
    # Top & bottom performing items
    st.markdown("#### 🏆 Kinerja Produk (Item Purchased)")
    item_counts = df_filtered['Item Purchased'].value_counts().reset_index()
    item_counts.columns = ['Nama Item', 'Jumlah Transaksi']
    
    sub_col1, sub_col2 = st.columns(2)
    with sub_col1:
        st.markdown("**Top 10 Produk Terlaris (Volume Tinggi):**")
        st.dataframe(item_counts.head(10), use_container_width=True, hide_index=True)
    with sub_col2:
        st.markdown("**Bottom 10 Produk Kurang Laris (Volume Rendah):**")
        st.dataframe(item_counts.tail(10), use_container_width=True, hide_index=True)
    st.caption("ℹ️ **Analisis Long-Tail:** Produk bottom-performing dapat dievaluasi untuk campaign diskon cuci gudang atau di-bundle dengan produk top-performing.")

# ----------------- TAB 4: INVENTORY PLANNING -----------------
with tab_inventory:
    st.markdown("### <span style='color: #FFB703;'>📦 Inventory Planning Dashboard</span>", unsafe_allow_html=True)
    
    # A. Velocity Kategori
    st.markdown("#### ⚡ Kategori Stock Velocity & Restock Priority Score")
    
    category_metrics = df_filtered.groupby('Category').agg(
        Jumlah_Transaksi=('Purchase Amount (USD)', 'count'),
        AOV=('Purchase Amount (USD)', 'mean'),
        Revenue=('Purchase Amount (USD)', 'sum')
    ).reset_index()
    
    total_revenue = category_metrics['Revenue'].sum()
    category_metrics['Revenue Share (%)'] = (category_metrics['Revenue'] / total_revenue * 100) if total_revenue > 0 else 0
    
    # Calculate Restock Priority Score
    tx_min = category_metrics['Jumlah_Transaksi'].min()
    tx_max = category_metrics['Jumlah_Transaksi'].max()
    aov_min = category_metrics['AOV'].min()
    aov_max = category_metrics['AOV'].max()
    

    category_metrics['norm_tx'] = category_metrics['Jumlah_Transaksi'].apply(lambda x: norm_val(x, tx_min, tx_max))
    category_metrics['norm_aov'] = category_metrics['AOV'].apply(lambda x: norm_val(x, aov_min, aov_max))
    category_metrics['Restock Priority Score'] = (category_metrics['norm_tx'] - category_metrics['norm_aov']).round(4)
    
    category_metrics = category_metrics.sort_values('Restock Priority Score', ascending=False)
    
    # Prettify table
    display_metrics = category_metrics.copy()
    display_metrics['AOV'] = display_metrics['AOV'].map('${:,.2f}'.format)
    display_metrics['Revenue'] = display_metrics['Revenue'].map('${:,.2f}'.format)
    display_metrics['Revenue Share (%)'] = display_metrics['Revenue Share (%)'].map('{:,.2f}%'.format)
    display_metrics['Restock Priority Score'] = display_metrics['Restock Priority Score'].map('{:,.4f}'.format)
    
    st.dataframe(
        display_metrics[['Category', 'Jumlah_Transaksi', 'AOV', 'Revenue', 'Revenue Share (%)', 'Restock Priority Score']],
        use_container_width=True,
        hide_index=True
    )
    
    st.markdown("""
    > [!NOTE]
    > **Restock Priority Score Formula:** `normalisasi(Jumlah Transaksi) - normalisasi(AOV)`.
    > Skor tinggi (mendekati 1.0) menunjukkan kategori dengan perputaran volume sangat cepat tapi nilai per barang rendah — butuh **restock cepat, kapasitas penyimpanan besar**.
    > Skor rendah (negatif) menandakan kategori bernilai tinggi tapi volume penjualan lambat — butuh **stok terbatas (Just-in-Time)** untuk mencegah overstock modal kerja.
    """)
    
    col1, col2 = st.columns(2)
    with col1:
        # Season x Category chart
        tx_by_cat_season = df_filtered.groupby(['Season','Category']).size().reset_index(name='Transactions')
        season_order = {'Spring': 0, 'Summer': 1, 'Fall': 2, 'Winter': 3}
        tx_by_cat_season['order'] = tx_by_cat_season['Season'].map(season_order)
        tx_by_cat_season = tx_by_cat_season.sort_values(['order', 'Category']).drop(columns='order')
        
        fig_inv = px.bar(
            tx_by_cat_season,
            x='Season',
            y='Transactions',
            color='Category',
            barmode='group',
            title="Volume Transaksi per Musim & Kategori (Sinyal Proyeksi Stok)",
            color_discrete_sequence=px.colors.qualitative.Pastel,
            text_auto=True
        )
        fig_inv.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Musim",
            yaxis_title="Volume Transaksi"
        )
        st.plotly_chart(fig_inv, use_container_width=True)
        st.caption("📦 **Rekomendasi Restock Musiman:** Sesuaikan stok pengaman (safety stock) berdasarkan fluktuasi historis per musim untuk menghindari stockout di musim puncak.")
        
    with col2:
        # Dynamic restock priority recommendation text
        highest_priority_cat = category_metrics.iloc[0]['Category'] if not category_metrics.empty else "N/A"
        lowest_priority_cat = category_metrics.iloc[-1]['Category'] if not category_metrics.empty else "N/A"
        st.markdown("#### 📝 Rekomendasi Alokasi Gudang & Stok")
        st.markdown(f"""
        1. 🚨 **Prioritas Utama Restock Volume:** Kategori **{highest_priority_cat}** memiliki prioritas tertinggi. Pastikan ketersediaan pasokan konstan karena barang cepat keluar gudang.
        2. 🔒 **Prioritas Pengendalian Modal:** Kategori **{lowest_priority_cat}** memiliki AOV tinggi tapi volume rendah. Kendalikan stok secara ketat, pertahankan minimum inventory level untuk mencegah pengendapan modal kerja.
        3. 🍂 **Musim Gugur (Fall) & Dingin (Winter):** Volume transaksi melonjak di musim Fall/Winter. Lakukan pembelian inventaris 1-2 bulan sebelumnya (pre-season sourcing).
        """)
        st.caption("⚙️ **Inventory Optimization:** Integrasikan data logistik pihak ketiga untuk melacak status supply chain real-time.")

# ----------------- TAB 5: CUSTOMER SERVICE & RETENSI -----------------
with tab_cs:
    st.markdown("### <span style='color: #10B981;'>🎧 Customer Service & Retensi Dashboard</span>", unsafe_allow_html=True)
    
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
        st.caption("🎯 **Churn Risk:** Model penskoran churn didasarkan pada frekuensi belanja rendah, rating rendah, status langganan non-aktif, dan jumlah transaksi historis yang sedikit.")

    st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    
    # B. Rating breakdown by Category & Risk Tier & Shipping SLA
    st.subheader("★ Analisis Rating Kepuasan Pelanggan (Review Rating)")
    
    col3, col4 = st.columns(2)
    with col3:
        rating_by_cat = df_filtered.groupby('Category')['Review Rating'].mean().reset_index()
        rating_by_cat = rating_by_cat.sort_values('Review Rating', ascending=False)
        fig_rating_cat = px.bar(
            rating_by_cat,
            x='Category',
            y='Review Rating',
            title="Rata-rata Rating Ulasan per Kategori Produk",
            color='Review Rating',
            color_continuous_scale='Bluered',
            text_auto='.2f'
        )
        fig_rating_cat.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig_rating_cat, use_container_width=True)
        st.caption("🏷️ **Rating per Kategori:** Deteksi apakah kualitas produk dari kategori tertentu memiliki masalah kepuasan pelanggan.")
        
    with col4:
        rating_by_risk = df_risk.groupby('risk_tier')['Review Rating'].mean().reset_index()
        risk_order = {'Low Risk': 0, 'Medium Risk': 1, 'High Risk': 2}
        rating_by_risk['order'] = rating_by_risk['risk_tier'].map(risk_order)
        rating_by_risk = rating_by_risk.sort_values('order').drop(columns='order')
        
        fig_rating_risk = px.bar(
            rating_by_risk,
            x='risk_tier',
            y='Review Rating',
            title="Rata-rata Rating Ulasan per Risk Tier Churn",
            color='risk_tier',
            color_discrete_map={
                'High Risk': '#EF4444',
                'Medium Risk': '#F59E0B',
                'Low Risk': '#10B981'
            },
            text_auto='.2f'
        )
        fig_rating_risk.update_layout(
            template="plotly_dark",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            showlegend=False
        )
        st.plotly_chart(fig_rating_risk, use_container_width=True)
        st.caption("⚠️ **Korelasi Rating & Churn:** Nilai rating rendah merupakan prediktor kuat kecenderungan pelanggan untuk berhenti berbelanja.")
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Shipping Type vs Avg Review Rating (Moved here from old Tab 3)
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
        paper_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig_ship, use_container_width=True)
    st.caption("🚚 **SLA Logistik:** Kecepatan dan keandalan pengiriman berkorelasi langsung dengan kepuasan ulasan pelanggan. Pastikan ekspedisi dengan rating rendah dievaluasi.")

# ----------------- TAB 6: MANAGEMENT STRATEGIC VIEW -----------------
with tab_mgmt:
    st.markdown("### <span style='color: #8B5CF6;'>🧭 Management Strategic View</span>", unsafe_allow_html=True)
    
    # A. 1-Page Summary Table
    st.markdown("#### 📊 Ringkasan Metrik Lintas Divisi (1-Halaman)")
    
    # Calculate components dynamically
    top_loc_name = df_filtered.groupby('Location')['Purchase Amount (USD)'].sum().idxmax()
    loc_pct, _ = check_location_concentration(df_filtered)
    
    # Sales
    item_counts = df_filtered['Item Purchased'].value_counts()
    top_item_name = item_counts.idxmax() if not item_counts.empty else "N/A"
    
    # Inventory
    category_metrics_mgmt = df_filtered.groupby('Category').agg(
        Jumlah_Transaksi=('Purchase Amount (USD)', 'count'),
        AOV=('Purchase Amount (USD)', 'mean'),
    ).reset_index()
    tx_min_m = category_metrics_mgmt['Jumlah_Transaksi'].min()
    tx_max_m = category_metrics_mgmt['Jumlah_Transaksi'].max()
    aov_min_m = category_metrics_mgmt['AOV'].min()
    aov_max_m = category_metrics_mgmt['AOV'].max()
    category_metrics_mgmt['norm_tx'] = category_metrics_mgmt['Jumlah_Transaksi'].apply(lambda x: norm_val(x, tx_min_m, tx_max_m))
    category_metrics_mgmt['norm_aov'] = category_metrics_mgmt['AOV'].apply(lambda x: norm_val(x, aov_min_m, aov_max_m))
    category_metrics_mgmt['Restock Priority Score'] = (category_metrics_mgmt['norm_tx'] - category_metrics_mgmt['norm_aov']).round(4)
    category_metrics_mgmt = category_metrics_mgmt.sort_values('Restock Priority Score', ascending=False)
    top_inv_priority = category_metrics_mgmt.iloc[0]['Category'] if not category_metrics_mgmt.empty else "N/A"
    
    # CS Churn
    df_risk_mgmt = calculate_churn_risk(df_filtered)
    risk_counts_m = df_risk_mgmt['risk_tier'].value_counts()
    high_risk_pct_m = (risk_counts_m.get('High Risk', 0) / len(df_risk_mgmt)) * 100
    
    # Management Promo
    roi_table_df = calculate_discount_roi(df_filtered)
    if not roi_table_df.empty:
        best_promo = roi_table_df.loc[roi_table_df['AOV Uplift (%)'].idxmax()]['Category']
        worst_promo = roi_table_df.loc[roi_table_df['AOV Uplift (%)'].idxmin()]['Category']
        best_uplift = roi_table_df.loc[roi_table_df['AOV Uplift (%)'].idxmax()]['AOV Uplift (%)']
        worst_uplift = roi_table_df.loc[roi_table_df['AOV Uplift (%)'].idxmin()]['AOV Uplift (%)']
        promo_info = f"Terbaik: {best_promo} (+{best_uplift:.1f}%), Terburuk: {worst_promo} ({worst_uplift:+.1f}%)"
    else:
        promo_info = "N/A"
        
    mgmt_data = [
        {"Divisi": "📣 Marketing", "Metrik Utama": "Top Region & Konsentrasi", "Nilai": f"{top_loc_name}", "Insight Singkat": f"Top 5 wilayah menyumbang {loc_pct:.1f}% total revenue."},
        {"Divisi": "💼 Sales", "Metrik Utama": "Total Transaksi & AOV", "Nilai": f"{total_tx:,} Tx (AOV: ${aov:.2f})", "Insight Singkat": f"Kategori terlaris: {df_filtered['Category'].value_counts().idxmax()}. Item: '{top_item_name}'."},
        {"Divisi": "📦 Inventory", "Metrik Utama": "Restock Priority", "Nilai": f"{top_inv_priority}", "Insight Singkat": f"Kategori '{top_inv_priority}' prioritas restock tertinggi karena volume tinggi."},
        {"Divisi": "🎧 Customer Service", "Metrik Utama": "Churn Risk & Avg Rating", "Nilai": f"{high_risk_pct_m:.1f}% High Risk", "Insight Singkat": f"Rata-rata Rating Kepuasan customer: {avg_rating:.2f}/5.0★."},
        {"Divisi": "🧭 Management", "Metrik Utama": "Discount ROI Summary", "Nilai": f"Revenue: ${total_rev:,.0f}", "Insight Singkat": promo_info}
    ]
    
    st.dataframe(pd.DataFrame(mgmt_data), use_container_width=True, hide_index=True)
    st.caption("📋 **Management Dash View:** Summary satu halaman memfasilitasi pengambilan keputusan strategis lintas divisi secara cepat bagi jajaran C-Level.")

    st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    
    # B. Discount ROI Table & Warning (Moved from old Tab 4)
    st.subheader("📊 Analisis Keefektifan Diskon (Discount ROI) per Kategori")
    
    # Discount Direction Conflict Warning
    direction_warning = check_discount_direction_conflict(df_filtered)
    if "⚠️ PERINGATAN:" in direction_warning:
        st.markdown(f"""
        <div class="rec-box" style="border-left-color: #EF4444; background-color: #2D1A1E;">
            <span style="font-size: 1.1rem; vertical-align: middle;">⚠️</span> 
            <strong style="color: #EF4444; font-size: 1rem;">Conflict Alert:</strong> 
            <div style="color: #F87171; font-size: 0.9rem; margin-top: 0.2rem;">{direction_warning}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("ℹ️ Tidak ada konflik arah diskon yang terdeteksi.")
        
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

    st.markdown("<hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)

    col_sim, col_rec = st.columns([1, 1])
    
    with col_sim:
        st.subheader("🔮 Simulasi Dampak Promosi terhadap AOV")
        st.write("Sesuaikan slider atau pilih preset skenario di bawah untuk memproyeksikan dampak perubahan alokasi diskon terhadap AOV keseluruhan:")
        
        # Scenario Preset Buttons
        preset_col1, preset_col2, preset_col3 = st.columns(3)
        if preset_col1.button("Skenario: -30% Diskon"):
            st.session_state['adj_pct'] = -30
        if preset_col2.button("Skenario: Baseline (0%)"):
            st.session_state['adj_pct'] = 0
        if preset_col3.button("Skenario: +30% Diskon"):
            st.session_state['adj_pct'] = 30
            
        if 'adj_pct' not in st.session_state:
            st.session_state['adj_pct'] = 20  # Set default value to 20%
            
        adj_pct = st.slider(
            "Sesuaikan Alokasi Diskon (%)",
            min_value=-50,
            max_value=50,
            key='adj_pct',
            step=5,
            help="Menambah/mengurangi proporsi transaksi yang diberikan diskon secara keseluruhan."
        )
        
        # Prepare Data for linear regression using scikit-learn
        df_reg = df_filtered.copy()
        df_reg['Discount_Numeric'] = df_reg['Discount Applied'].apply(lambda x: 1 if x == 'Yes' else 0)
        df_reg = df_reg.dropna(subset=['Discount_Numeric', 'Purchase Amount (USD)'])
        
        if len(df_reg) > 0:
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
        else:
            st.warning("Data regresi tidak cukup untuk simulasi.")
            
        st.markdown("""
        <div style="font-size: 0.75rem; color: #64748B; padding-top: 1rem; border-top: 1px solid rgba(255,255,255,0.05);">
            ⚠️ <em>Estimasi ilustratif berdasarkan pola historis linear. Perilaku customer asli dapat bervariasi.</em>
        </div>
        """, unsafe_allow_html=True)
        
    with col_rec:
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
        st.caption("🧭 **Rekomendasi C-Level:** Prioritaskan win-back campaign pada segmen High-Risk dan optimalkan alokasi diskon agar tidak menggerus profitabilitas.")
