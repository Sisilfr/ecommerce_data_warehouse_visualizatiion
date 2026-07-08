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
