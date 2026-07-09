import pandas as pd
import numpy as np

def calculate_churn_risk(df):
    """
    Calculates churn risk points for each customer based on:
    - Frequency of Purchases: infrequent (Annually, Quarterly, Every 3 Months) -> higher risk
    - Review Rating: low (< 3.0) -> higher risk
    - Subscription Status: 'No' -> higher risk
    - Previous Purchases: low (< 10) -> higher risk
    
    Categorizes customers into: High Risk, Medium Risk, Low Risk.
    """
    # Create a copy to avoid SettingWithCopyWarning
    df_risk = df.copy()
    
    # Initialize risk points
    df_risk['risk_points'] = 0
    
    # 1. Subscription Status (Max 25 pts)
    if 'Subscription Status' in df_risk.columns:
        df_risk.loc[df_risk['Subscription Status'] == 'No', 'risk_points'] += 25
        
    # 2. Frequency of Purchases (Max 25 pts)
    if 'Frequency of Purchases' in df_risk.columns:
        # High risk frequencies
        df_risk.loc[df_risk['Frequency of Purchases'] == 'Annually', 'risk_points'] += 25
        df_risk.loc[df_risk['Frequency of Purchases'].isin(['Quarterly', 'Every 3 Months']), 'risk_points'] += 20
        df_risk.loc[df_risk['Frequency of Purchases'] == 'Monthly', 'risk_points'] += 10
        # Frequent buyers (Weekly, Bi-Weekly, etc.) get 0 extra risk points
        
    # 3. Review Rating (Max 30 pts)
    if 'Review Rating' in df_risk.columns:
        # Handle ratings
        df_risk.loc[df_risk['Review Rating'] < 3.0, 'risk_points'] += 30
        df_risk.loc[(df_risk['Review Rating'] >= 3.0) & (df_risk['Review Rating'] < 4.0), 'risk_points'] += 15
        
    # 4. Previous Purchases (Max 20 pts)
    if 'Previous Purchases' in df_risk.columns:
        df_risk.loc[df_risk['Previous Purchases'] < 10, 'risk_points'] += 20
        df_risk.loc[(df_risk['Previous Purchases'] >= 10) & (df_risk['Previous Purchases'] < 25), 'risk_points'] += 10

    # Categorize into tiers
    # High Risk: >= 60 pts
    # Medium Risk: 35-59 pts
    # Low Risk: < 35 pts
    df_risk['risk_tier'] = 'Low Risk'
    df_risk.loc[df_risk['risk_points'] >= 35, 'risk_tier'] = 'Medium Risk'
    df_risk.loc[df_risk['risk_points'] >= 60, 'risk_tier'] = 'High Risk'
    
    return df_risk

def calculate_discount_roi(df):
    """
    Calculates AOV and order counts with and without discounts per category,
    then evaluates the ROI of discount campaigns.
    """
    if 'Category' not in df.columns or 'Discount Applied' not in df.columns or 'Purchase Amount (USD)' not in df.columns:
        return pd.DataFrame()
        
    categories = df['Category'].unique()
    roi_data = []
    
    for cat in categories:
        df_cat = df[df['Category'] == cat]
        
        df_disc = df_cat[df_cat['Discount Applied'] == 'Yes']
        df_nodisc = df_cat[df_cat['Discount Applied'] == 'No']
        
        aov_disc = df_disc['Purchase Amount (USD)'].mean() if len(df_disc) > 0 else 0
        aov_nodisc = df_nodisc['Purchase Amount (USD)'].mean() if len(df_nodisc) > 0 else 0
        
        count_disc = len(df_disc)
        count_nodisc = len(df_nodisc)
        
        uplift_usd = aov_disc - aov_nodisc
        uplift_pct = (uplift_usd / aov_nodisc * 100) if aov_nodisc > 0 else 0
        
        # Determine Recommendation Recommendation
        if uplift_pct > 5.0:
            rec = "Sangat Efektif (Pertahankan Diskon)"
            status = "success"
        elif uplift_pct >= 0:
            rec = "Kurang Efektif (Review Ulang / Bundling)"
            status = "warning"
        else:
            rec = "Tidak Efektif (Kurangi / Stop Diskon)"
            status = "danger"
            
        roi_data.append({
            'Category': cat,
            'AOV (With Discount)': round(aov_disc, 2),
            'AOV (No Discount)': round(aov_nodisc, 2),
            'AOV Uplift ($)': round(uplift_usd, 2),
            'AOV Uplift (%)': round(uplift_pct, 2),
            'Tx (With Discount)': count_disc,
            'Tx (No Discount)': count_nodisc,
            'Recommendation': rec,
            'Status': status
        })
        
    return pd.DataFrame(roi_data)

def generate_headline_insight(df):
    """
    Generates a dynamic 1-sentence headline for Tab 1.
    """
    if len(df) == 0:
        return "Tidak ada data yang tersedia untuk filter saat ini."
        
    # Top Category
    top_cat = "N/A"
    if 'Category' in df.columns and 'Purchase Amount (USD)' in df.columns:
        cat_rev = df.groupby('Category')['Purchase Amount (USD)'].sum()
        if not cat_rev.empty:
            top_cat = cat_rev.idxmax()
            
    # Top Season
    top_season = "N/A"
    if 'Season' in df.columns and 'Purchase Amount (USD)' in df.columns:
        season_rev = df.groupby('Season')['Purchase Amount (USD)'].sum()
        if not season_rev.empty:
            top_season = season_rev.idxmax()
            
    # Avg Rating
    avg_rating = 0.0
    if 'Review Rating' in df.columns:
        avg_rating = df['Review Rating'].mean()
        
    return f"Revenue didominasi oleh kategori **{top_cat}** dan paling tinggi di musim **{top_season}**, dengan rata-rata Rating Kepuasan customer sebesar **{avg_rating:.1f}/5.0**."

def generate_summary_insights(df):
    """
    Generates 5-7 dynamic strategic insights for Tab 5.
    Returns a list of dicts: {'finding': str, 'recommendation': str}
    """
    insights = []
    if len(df) == 0:
        return insights
        
    # 1. Subscription Value
    if 'Subscription Status' in df.columns and 'Purchase Amount (USD)' in df.columns:
        sub_group = df.groupby('Subscription Status')['Purchase Amount (USD)'].agg(['mean', 'count'])
        if 'Yes' in sub_group.index and 'No' in sub_group.index:
            aov_sub = sub_group.loc['Yes', 'mean']
            aov_nosub = sub_group.loc['No', 'mean']
            pct_diff = (aov_sub - aov_nosub) / aov_nosub * 100
            
            diff_text = "lebih tinggi" if pct_diff > 0 else "lebih rendah"
            finding = f"AOV customer subscription (${aov_sub:.1f}) {diff_text} {abs(pct_diff):.1f}% dibandingkan non-subscriber (${aov_nosub:.1f})."
            
            if pct_diff > 0:
                recommendation = "Dorong program subscription dengan memberikan free trial 1 bulan kepada non-subscriber yang memiliki review rating tinggi (>4.0) untuk menaikkan average order value."
            else:
                recommendation = "Kaji ulang benefits program subscription karena belanja rata-rata mereka belum melampaui non-subscriber. Berikan diskon loyalitas eksklusif bagi subscriber."
            insights.append({'finding': finding, 'recommendation': recommendation})

    # 2. Top Location
    if 'Location' in df.columns and 'Purchase Amount (USD)' in df.columns:
        loc_rev = df.groupby('Location')['Purchase Amount (USD)'].sum()
        if not loc_rev.empty:
            top_loc = loc_rev.idxmax()
            top_loc_pct = (loc_rev.max() / loc_rev.sum()) * 100
            finding = f"Lokasi **{top_loc}** memberikan kontribusi revenue tertinggi sebesar {top_loc_pct:.1f}% dari total revenue terfilter."
            recommendation = f"Fokuskan alokasi campaign marketing lokal dan sediakan opsi free shipping promo di wilayah **{top_loc}** untuk mempertahankan pangsa pasar dominan."
            insights.append({'finding': finding, 'recommendation': recommendation})

    # 3. Discount Impact
    roi_df = calculate_discount_roi(df)
    if not roi_df.empty:
        # Find best and worst categories based on AOV Uplift (%)
        best_cat_row = roi_df.loc[roi_df['AOV Uplift (%)'].idxmax()]
        worst_cat_row = roi_df.loc[roi_df['AOV Uplift (%)'].idxmin()]
        
        if best_cat_row['AOV Uplift (%)'] > 0:
            finding = f"Pemberian diskon paling efektif pada kategori **{best_cat_row['Category']}** (AOV naik {best_cat_row['AOV Uplift (%)']:.1f}%), sedangkan kategori **{worst_cat_row['Category']}** tidak efektif (AOV naik/turun {worst_cat_row['AOV Uplift (%)']:.1f}%)."
            recommendation = f"Kurangi alokasi diskon langsung di kategori **{worst_cat_row['Category']}** untuk mencegah penggerusan margin, lalu alihkan ke kategori **{best_cat_row['Category']}** yang terbukti menaikkan spend."
            insights.append({'finding': finding, 'recommendation': recommendation})

    # 4. Churn Risk
    df_risk = calculate_churn_risk(df)
    if 'risk_tier' in df_risk.columns:
        tier_counts = df_risk['risk_tier'].value_counts()
        high_risk_count = tier_counts.get('High Risk', 0)
        high_risk_pct = (high_risk_count / len(df_risk)) * 100
        
        finding = f"Sebanyak **{high_risk_pct:.1f}%** customer ({high_risk_count} orang) masuk dalam kategori **High Risk Churn**."
        recommendation = "Kirimkan email retensi otomatis berisi penawaran khusus 'win-back campaign' atau survey kepuasan khusus kepada customer High Risk ini sebelum mereka benar-benar churn."
        insights.append({'finding': finding, 'recommendation': recommendation})

    # 5. Payment Preference
    if 'Payment Method' in df.columns:
        pay_counts = df['Payment Method'].value_counts()
        if not pay_counts.empty:
            top_pay = pay_counts.idxmax()
            top_pay_pct = (pay_counts.max() / pay_counts.sum()) * 100
            finding = f"Metode pembayaran **{top_pay}** paling disukai customer dengan porsi transaksi sebesar {top_pay_pct:.1f}%."
            recommendation = f"Kerja sama eksklusif dengan channel pembayaran **{top_pay}** (misalnya program cashback atau cicilan 0%) untuk meningkatkan conversion rate saat check out."
            insights.append({'finding': finding, 'recommendation': recommendation})

    # 6. Shipping vs Rating
    if 'Shipping Type' in df.columns and 'Review Rating' in df.columns:
        ship_ratings = df.groupby('Shipping Type')['Review Rating'].mean()
        if not ship_ratings.empty:
            worst_ship = ship_ratings.idxmin()
            worst_ship_rating = ship_ratings.min()
            finding = f"Pengiriman tipe **{worst_ship}** mendapatkan rata-rata rating terendah yaitu **{worst_ship_rating:.2f}/5.0**."
            recommendation = f"Evaluasi SLA dan kualitas layanan kurir mitra pengiriman tipe **{worst_ship}** karena berkorelasi dengan rendahnya kepuasan customer."
            insights.append({'finding': finding, 'recommendation': recommendation})

    return insights

def add_sample_size_warning(df, groupby_cols, min_n=30):
    """Return list of (group_tuple, n) where n < min_n, untuk ditampilkan sebagai caption warning."""
    if df.empty:
        return pd.DataFrame()
    counts = df.groupby(groupby_cols).size().reset_index(name='n')
    low_n = counts[counts['n'] < min_n]
    return low_n

def get_sample_size_warning_text(df, groupby_cols, min_n=30):
    low_n = add_sample_size_warning(df, groupby_cols, min_n)
    if low_n.empty:
        return None
    items = []
    for _, row in low_n.iterrows():
        label = "–".join([str(row[col]) for col in groupby_cols])
        items.append(f"{label} (n={row['n']})")
    return f"⚠️ Kombinasi berikut memiliki sampel kecil (n<{min_n}) dan rentan bias: {', '.join(items)}. Interpretasikan dengan hati-hati."

def check_discount_direction_conflict(df):
    """
    Deteksi otomatis kategori mana yang diskonnya menurunkan AOV vs menaikkan,
    dan generate warning dalam Bahasa Indonesia jika ada kategori dengan efek negatif.
    """
    roi = calculate_discount_roi(df)
    if roi.empty:
        return "Data ROI diskon tidak tersedia."
    
    negatives = roi[roi['AOV Uplift ($)'] < 0]
    positives = roi[roi['AOV Uplift ($)'] > 0]
    
    text_parts = []
    if not positives.empty:
        pos_cats = ", ".join([f"**{row['Category']}** (+{row['AOV Uplift (%)']:.1f}%)" for _, row in positives.iterrows()])
        text_parts.append(f"Kategori dengan **peningkatan** AOV saat diberi diskon: {pos_cats}.")
        
    if not negatives.empty:
        neg_cats = ", ".join([f"**{row['Category']}** ({row['AOV Uplift (%)']:.1f}%)" for _, row in negatives.iterrows()])
        text_parts.append(f"⚠️ **PERINGATAN:** Kategori berikut mengalami **penurunan** AOV saat diberi diskon (potensi margin tergerus): {neg_cats}. Disarankan untuk membatasi atau menghentikan program diskon langsung pada kategori tersebut.")
    else:
        text_parts.append("Tidak ada kategori yang mengalami penurunan AOV saat diberi diskon.")
        
    return "\n\n".join(text_parts)

def check_payment_method_concentration(df):
    """
    Hitung % revenue dari 4 metode pembayaran teratas vs sisanya untuk highlight ketimpangan.
    """
    if len(df) == 0 or 'Payment Method' not in df.columns or 'Purchase Amount (USD)' not in df.columns:
        return "Data pembayaran tidak memadai."
        
    pay_rev = df.groupby('Payment Method')['Purchase Amount (USD)'].sum().sort_values(ascending=False)
    if len(pay_rev) == 0:
        return "Data pembayaran tidak tersedia."
        
    total_rev = pay_rev.sum()
    top_4_rev = pay_rev.head(4).sum()
    pct_top_4 = (top_4_rev / total_rev) * 100
    
    top_4_names = ", ".join([f"{name} ({val/total_rev*100:.1f}%)" for name, val in pay_rev.head(4).items()])
    
    text = f"Empat metode pembayaran teratas ({top_4_names}) mendominasi **{pct_top_4:.1f}%** dari total transaksi belanja. "
    if pct_top_4 > 80:
        text += "Terjadi konsentrasi pembayaran yang sangat tinggi pada metode ini. Disarankan melakukan integrasi promosi eksklusif pada channel-channel tersebut."
    else:
        text += "Distribusi pembayaran relatif merata di berbagai metode."
    return text

def check_location_concentration(df):
    """
    Hitung % revenue dari top 5 lokasi vs total untuk kuantifikasi konsentrasi geografis.
    """
    if len(df) == 0 or 'Location' not in df.columns or 'Purchase Amount (USD)' not in df.columns:
        return 0.0, "Data lokasi tidak tersedia."
    loc_rev = df.groupby('Location')['Purchase Amount (USD)'].sum()
    if loc_rev.empty:
        return 0.0, "Data lokasi tidak tersedia."
    
    total_rev = loc_rev.sum()
    top_5 = loc_rev.nlargest(5)
    top_5_rev = top_5.sum()
    pct = (top_5_rev / total_rev) * 100
    
    top_5_names = ", ".join([f"{name} (${val:,.0f})" for name, val in top_5.items()])
    text = f"Top 5 wilayah kontributor tertinggi ({top_5_names}) menguasai **{pct:.1f}%** dari keseluruhan penjualan. Strategi pemasaran lokal sebaiknya dipusatkan di wilayah-wilayah kunci ini."
    return pct, text

def generate_cross_division_summary(df):
    """
    Menghasilkan 1 kalimat insight teratas per divisi (Bahasa Indonesia) untuk tab Executive Summary.
    Returns a list of dicts: [{'division': str, 'one_liner': str}]
    """
    summary = []
    if len(df) == 0:
        return summary
        
    # 1. Marketing & Segmentasi
    loc_rev = df.groupby('Location')['Purchase Amount (USD)'].sum()
    top_loc = loc_rev.idxmax() if not loc_rev.empty else "N/A"
    sub_rate = (len(df[df['Subscription Status'] == 'Yes']) / len(df)) * 100 if len(df) > 0 else 0
    summary.append({
        "division": "📣 Marketing & Segmentasi",
        "one_liner": f"Pangsa pasar utama terkonsentrasi di wilayah **{top_loc}** dengan tingkat program berlangganan (Subscription Rate) sebesar **{sub_rate:.1f}%**."
    })
    
    # 2. Sales Performance
    item_counts = df.groupby('Item Purchased').size()
    top_item = item_counts.idxmax() if not item_counts.empty else "N/A"
    elec_df = df[df['Category'] == 'Electronics']
    if len(elec_df) > 0:
        elec_aov = elec_df['Purchase Amount (USD)'].mean()
        sales_line = f"Transaksi terlaris adalah produk **{top_item}**. Kategori **Electronics** bertindak sebagai pendorong margin dengan AOV tertinggi (**${elec_aov:.2f}**)."
    else:
        sales_line = f"Transaksi terlaris adalah produk **{top_item}**."
    summary.append({
        "division": "💼 Sales Performance",
        "one_liner": sales_line
    })
    
    # 3. Inventory Planning
    cat_counts = df['Category'].value_counts()
    if not cat_counts.empty:
        top_cat = cat_counts.idxmax()
        inv_line = f"Kategori **{top_cat}** memiliki kecepatan perputaran (velocity) stok tertinggi. Perlu pengawasan ketat agar tidak kehabisan stok (stockout)."
    else:
        inv_line = "Data inventaris tidak tersedia."
    summary.append({
        "division": "📦 Inventory Planning",
        "one_liner": inv_line
    })
    
    # 4. Customer Service & Retensi
    df_risk = calculate_churn_risk(df)
    high_risk_count = len(df_risk[df_risk['risk_tier'] == 'High Risk'])
    high_risk_pct = (high_risk_count / len(df_risk)) * 100 if len(df_risk) > 0 else 0
    summary.append({
        "division": "🎧 Customer Service & Retensi",
        "one_liner": f"Sebanyak **{high_risk_pct:.1f}%** pelanggan memiliki risiko churn tinggi (*High Risk*). Evaluasi layanan pengiriman/SLA mendesak dilakukan."
    })
    
    # 5. Management Strategic View
    roi_df = calculate_discount_roi(df)
    if not roi_df.empty:
        best_cat_row = roi_df.loc[roi_df['AOV Uplift (%)'].idxmax()]
        worst_cat_row = roi_df.loc[roi_df['AOV Uplift (%)'].idxmin()]
        mgmt_line = f"Promosi diskon paling efektif meningkatkan AOV di kategori **{best_cat_row['Category']}** (+{best_cat_row['AOV Uplift (%)']:.1f}%), namun merugikan di kategori **{worst_cat_row['Category']}** ({worst_cat_row['AOV Uplift (%)']:.1f}%)."
    else:
        mgmt_line = "Optimasi promosi diskon memerlukan evaluasi data lebih lanjut."
    summary.append({
        "division": "🧭 Management Strategic View",
        "one_liner": mgmt_line
    })
    
    return summary

def check_subscription_effectiveness(df):
    """
    Bandingkan frekuensi belanja antara subscriber dan non-subscriber.
    """
    if len(df) == 0 or 'Subscription Status' not in df.columns or 'Frequency of Purchases' not in df.columns:
        return "Data subscription tidak memadai."
    
    sub_yes = df[df['Subscription Status'] == 'Yes']
    sub_no = df[df['Subscription Status'] == 'No']
    
    # High frequency: 'Weekly', 'Bi-Weekly', 'Monthly'
    high_freq = ['Weekly', 'Bi-Weekly', 'Monthly']
    
    n_yes = len(sub_yes)
    n_no = len(sub_no)
    
    if n_yes == 0 or n_no == 0:
        return "Data pembanding subscriber/non-subscriber tidak lengkap."
        
    yes_high = sub_yes['Frequency of Purchases'].isin(high_freq).sum()
    no_high = sub_no['Frequency of Purchases'].isin(high_freq).sum()
    
    pct_yes_high = (yes_high / n_yes) * 100
    pct_no_high = (no_high / n_no) * 100
    
    diff = pct_yes_high - pct_no_high
    
    text = f"Proporsi belanja berkala tinggi (Weekly/Bi-Weekly/Monthly) untuk Subscriber: **{pct_yes_high:.1f}%** vs Non-Subscriber: **{pct_no_high:.1f}%**. "
    if diff < 0:
        text += "⚠️ **Sinyal Kritis:** Non-subscriber memiliki frekuensi belanja berkala tinggi yang lebih besar dibandingkan subscriber. Program subscription saat ini belum efektif mendorong repeat purchase."
    else:
        text += "Program subscription berjalan cukup baik dalam mendorong repeat purchase."
    return text
