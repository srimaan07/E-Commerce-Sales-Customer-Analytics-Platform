import pandas as pd
import numpy as np

def calculate_rfm(df_orders, reference_date=None):
    """
    Calculates RFM metrics (Recency, Frequency, Monetary) for each customer:
    - Recency: Days since last order relative to reference_date
    - Frequency: Total distinct order count
    - Monetary: Total purchase revenue
    """
    # Parse date column
    df = df_orders.copy()
    df["order_date"] = pd.to_datetime(df["order_date"])
    
    if reference_date is None:
        # Default to max date + 1 day
        reference_date = df["order_date"].max() + pd.Timedelta(days=1)
    else:
        reference_date = pd.to_datetime(reference_date)
        
    rfm = df.groupby("customer_id").agg(
        recency=("order_date", lambda x: (reference_date - x.max()).days),
        frequency=("order_id", "nunique"),
        monetary=("revenue", "sum")
    ).reset_index()
    
    return rfm

def assign_rfm_scores(df_rfm):
    """
    Assigns R, F, M scores from 1 to 5 based on quintiles.
    Recency: Lower values (fewer days) -> higher score (5)
    Frequency, Monetary: Higher values -> higher score (5)
    """
    df = df_rfm.copy()
    
    # R score: smaller recency is better
    df["R_Score"] = pd.qcut(df["recency"], q=5, labels=[5, 4, 3, 2, 1])
    
    # F and M scores: larger frequency/monetary is better
    # Handle possible duplicate bin edges in frequency using rank or duplicates='drop'
    try:
        df["F_Score"] = pd.qcut(df["frequency"], q=5, labels=[1, 2, 3, 4, 5])
    except ValueError:
        # If too many customers have same frequency (e.g. 1 order), use rank-based binning
        df["F_Score"] = pd.qcut(df["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5])
        
    df["M_Score"] = pd.qcut(df["monetary"], q=5, labels=[1, 2, 3, 4, 5])
    
    # Convert scores to integers
    df["R_Score"] = df["R_Score"].astype(int)
    df["F_Score"] = df["F_Score"].astype(int)
    df["M_Score"] = df["M_Score"].astype(int)
    
    df["RFM_Segment_Code"] = df["R_Score"].astype(str) + df["F_Score"].astype(str) + df["M_Score"].astype(str)
    
    return df

def map_rfm_segment(r, f, m):
    """
    Maps RFM scores into e-commerce segments:
    - Champions: Recent, frequent, and high spend (R 4-5, F 4-5, M 4-5)
    - Loyal Customers: Buy regularly, spend well (R 3-5, F 3-5, M 3-5)
    - Potential Loyalists: Recent buyers, moderate freq/spend (R 4-5, F 1-3, M 2-4)
    - At Risk: Big spenders/frequent buyers who haven't purchased in a while (R 1-2, F 3-5, M 3-5)
    - Lost Customers: Low scores across all metrics (R 1-2, F 1-2, M 1-2)
    """
    # Rule engine
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    elif r >= 3 and f >= 3 and m >= 3:
        return "Loyal Customers"
    elif r >= 4 and f <= 3 and m >= 2:
        return "Potential Loyalists"
    elif r <= 2 and f >= 3 and m >= 3:
        return "At Risk"
    elif r <= 2 and f <= 2 and m <= 2:
        return "Lost Customers"
    else:
        # Catch-all classification for boundary scores
        if r >= 3:
            return "Potential Loyalists"
        else:
            return "At Risk"

def run_segmentation_analysis(df_orders):
    """
    Runs full RFM segmentation and maps segments.
    Returns dataframe with RFM metrics, scores, and segments.
    """
    df_rfm = calculate_rfm(df_orders)
    df_scored = assign_rfm_scores(df_rfm)
    
    df_scored["Customer_Segment"] = df_scored.apply(
        lambda row: map_rfm_segment(row["R_Score"], row["F_Score"], row["M_Score"]), 
        axis=1
    )
    
    return df_scored

def get_segment_recommendations():
    """
    Returns marketing and business recommendations for each customer segment.
    """
    return {
        "Champions": {
            "Description": "High recency, high frequency, and high monetary value. They are your most valuable customers.",
            "Marketing Strategy": "Upsell premium products, invite to exclusive loyalty programs, request reviews/referrals, offer early access to new collections."
        },
        "Loyal Customers": {
            "Description": "Regular buyers with decent spending habits. Highly responsive to brand value.",
            "Marketing Strategy": "Offer personalized product recommendations, personalized thank-you emails, run cross-selling campaigns, offer rewards for consistency."
        },
        "Potential Loyalists": {
            "Description": "Recent customers who have made a few purchases. High potential to become loyal.",
            "Marketing Strategy": "Provide welcome discounts for subsequent purchases, send educational product content, run onboarding email sequences, offer multi-buy discounts."
        },
        "At Risk": {
            "Description": "High value and frequency in the past, but haven't purchased in a long time. Churn risk.",
            "Marketing Strategy": "Send win-back emails ('We miss you!'), offer high-value coupons, run surveys to understand issues, highlight new products that align with past purchases."
        },
        "Lost Customers": {
            "Description": "Low recency, low frequency, and low monetary value. Inactive for a long time.",
            "Marketing Strategy": "Re-engage via cheap bulk campaigns, offer extreme clearance discounts, or prioritize marketing budget elsewhere (low ROI)."
        }
    }
