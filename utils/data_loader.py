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
        
    # Handle missing values in Review Rating
    if 'Review Rating' in df.columns:
        mean_rating = df['Review Rating'].astype(float).mean()
        # Round mean rating to 1 decimal place (e.g., 3.8)
        df['Review Rating'] = df['Review Rating'].fillna(round(mean_rating, 1))
        
    # Handle any other missing values
    df = df.fillna("Unknown")
    
    # Convert numeric columns explicitly to numeric types
    numeric_cols = ['Age', 'Purchase Amount (USD)', 'Review Rating', 'Previous Purchases']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
    return df
