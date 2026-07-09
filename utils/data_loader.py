import pandas as pd
import streamlit as st

@st.cache_data
def load_data(file_path="data/customer_shopping_behavior.csv"):
    """
    Loads, cleans, and caches the customer shopping behavior dataset.
    """
    df = pd.read_csv(file_path)
    
    # Light cleaning: Strip column names to avoid whitespace issues
    df.columns = [col.strip() for col in df.columns]
    
    # Strip string fields
    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].astype(str).str.strip()
        
    # Normalize Season names (Autumn -> Fall)
    if 'Season' in df.columns:
        df['Season'] = df['Season'].replace({'Autumn': 'Fall'})
        
    # Convert numeric columns explicitly to numeric types first
    numeric_cols = ['Age', 'Purchase Amount (USD)', 'Review Rating', 'Previous Purchases']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
    # Handle missing values in Review Rating
    if 'Review Rating' in df.columns:
        mean_rating = df['Review Rating'].mean()
        df['Review Rating'] = df['Review Rating'].fillna(round(mean_rating, 1))
        
    # Handle missing values in Purchase Amount
    if 'Purchase Amount (USD)' in df.columns:
        mean_amount = df['Purchase Amount (USD)'].mean()
        df['Purchase Amount (USD)'] = df['Purchase Amount (USD)'].fillna(round(mean_amount, 2))
        
    # Handle missing values in Previous Purchases
    if 'Previous Purchases' in df.columns:
        median_purchases = df['Previous Purchases'].median()
        df['Previous Purchases'] = df['Previous Purchases'].fillna(int(median_purchases) if not pd.isna(median_purchases) else 0)
        
    # Handle missing values in Age
    if 'Age' in df.columns:
        mean_age = df['Age'].mean()
        df['Age'] = df['Age'].fillna(int(mean_age) if not pd.isna(mean_age) else 35)
        
    # Handle any other missing values in categorical columns
    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].fillna("Unknown")

            
    return df
