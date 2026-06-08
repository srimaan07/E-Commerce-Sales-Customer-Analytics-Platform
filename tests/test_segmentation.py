import pytest
import pandas as pd
from src.segmentation import calculate_rfm, assign_rfm_scores, map_rfm_segment

def test_calculate_rfm():
    # Setup mock orders
    orders_data = {
        "customer_id": ["C1", "C1", "C2"],
        "order_id": ["O1", "O2", "O3"],
        "order_date": ["2025-01-01", "2025-01-10", "2025-01-05"],
        "revenue": [100.0, 150.0, 50.0]
    }
    df = pd.DataFrame(orders_data)
    
    # Calculate relative to reference date 2025-01-11
    rfm = calculate_rfm(df, reference_date="2025-01-11")
    
    # Assertions
    assert len(rfm) == 2
    
    c1 = rfm[rfm["customer_id"] == "C1"].iloc[0]
    # last order was 2025-01-10, reference date 2025-01-11 -> 1 day recency
    assert c1["recency"] == 1
    assert c1["frequency"] == 2
    assert c1["monetary"] == 250.0
    
    c2 = rfm[rfm["customer_id"] == "C2"].iloc[0]
    # last order was 2025-01-05, reference date 2025-01-11 -> 6 days recency
    assert c2["recency"] == 6
    assert c2["frequency"] == 1
    assert c2["monetary"] == 50.0

def test_map_rfm_segment():
    # Champions: r >= 4, f >= 4, m >= 4
    assert map_rfm_segment(5, 5, 5) == "Champions"
    assert map_rfm_segment(4, 4, 4) == "Champions"
    
    # Loyal Customers: r >= 3, f >= 3, m >= 3 (and not champions)
    assert map_rfm_segment(3, 4, 3) == "Loyal Customers"
    assert map_rfm_segment(4, 3, 5) == "Loyal Customers"
    
    # Potential Loyalists: r >= 4, f <= 3, m >= 2
    assert map_rfm_segment(5, 2, 3) == "Potential Loyalists"
    assert map_rfm_segment(4, 1, 4) == "Potential Loyalists"
    
    # At Risk: r <= 2, f >= 3, m >= 3
    assert map_rfm_segment(1, 4, 4) == "At Risk"
    assert map_rfm_segment(2, 3, 5) == "At Risk"
    
    # Lost Customers: r <= 2, f <= 2, m <= 2
    assert map_rfm_segment(1, 1, 1) == "Lost Customers"
    assert map_rfm_segment(2, 2, 2) == "Lost Customers"
