import pytest
import pandas as pd
import numpy as np
from src.forecasting import prepare_forecasting_data, split_time_series

def test_prepare_forecasting_data():
    # Setup 12 weeks of daily mock orders to test lags and rolling windows
    dates = pd.date_range(start="2025-01-01", periods=90, freq="D")
    orders_data = {
        "order_date": dates,
        "order_id": [f"ORD-{i}" for i in range(90)],
        "customer_id": [f"C-{i}" for i in range(90)],
        "revenue": [100.0] * 90,
        "profit": [20.0] * 90
    }
    df = pd.DataFrame(orders_data)
    
    df_features = prepare_forecasting_data(df)
    
    # Assertions
    # Checking that features are generated
    assert len(df_features) > 0
    assert "sales" in df_features.columns
    assert "lag_1" in df_features.columns
    assert "lag_2" in df_features.columns
    assert "rolling_mean_4" in df_features.columns
    assert "week_of_year" in df_features.columns
    
    # Check that there are no NaN values left in features dataframe
    assert df_features.isna().sum().sum() == 0

def test_split_time_series():
    # Setup mock features dataframe with 40 rows
    dates = pd.date_range(start="2025-01-01", periods=40, freq="W")
    data = {
        "date": dates,
        "sales": [100.0] * 40,
        "lag_1": [100.0] * 40,
        "lag_2": [100.0] * 40,
        "lag_4": [100.0] * 40,
        "lag_8": [100.0] * 40,
        "rolling_mean_4": [100.0] * 40,
        "rolling_mean_8": [100.0] * 40,
        "week_of_year": [1] * 40,
        "month": [1] * 40,
        "year": [2025] * 40
    }
    df = pd.DataFrame(data)
    
    # Split with 10 test weeks
    X_train, X_test, y_train, y_test, train, test = split_time_series(df, test_weeks=10)
    
    assert len(X_train) == 30
    assert len(X_test) == 10
    assert len(y_train) == 30
    assert len(y_test) == 10
    
    # Chronological order verification
    # The last row of train should precede the first row of test
    assert train["date"].max() < test["date"].min()
