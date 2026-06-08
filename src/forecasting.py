import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from xgboost import XGBRegressor

def prepare_forecasting_data(df_orders):
    """
    Aggregates orders to a weekly level and engineers features for ML modeling:
    - Weekly revenue target
    - Lag features (1, 2, 4, 8 weeks)
    - Rolling mean features (4, 8 weeks)
    - Calendar features (week_of_year, month, year)
    """
    df = df_orders.copy()
    df["order_date"] = pd.to_datetime(df["order_date"])
    
    # Set index and resample weekly (W-MON format: weeks starting Mondays)
    df_weekly = df.set_index("order_date").resample("W-MON")["revenue"].sum().reset_index()
    df_weekly.columns = ["date", "sales"]
    
    # Feature Engineering: Lags
    df_weekly["lag_1"] = df_weekly["sales"].shift(1)
    df_weekly["lag_2"] = df_weekly["sales"].shift(2)
    df_weekly["lag_4"] = df_weekly["sales"].shift(4)
    df_weekly["lag_8"] = df_weekly["sales"].shift(8)
    
    # Feature Engineering: Rolling windows
    df_weekly["rolling_mean_4"] = df_weekly["sales"].shift(1).rolling(window=4).mean()
    df_weekly["rolling_mean_8"] = df_weekly["sales"].shift(1).rolling(window=8).mean()
    
    # Calendar features
    df_weekly["week_of_year"] = df_weekly["date"].dt.isocalendar().week.astype(int)
    df_weekly["month"] = df_weekly["date"].dt.month
    df_weekly["year"] = df_weekly["date"].dt.year
    
    # Drop rows with NaN due to lagging/rolling
    df_features = df_weekly.dropna().reset_index(drop=True)
    return df_features

def split_time_series(df_features, test_weeks=26):
    """
    Splits time-series data chronologically (no random shuffle) to prevent data leakage.
    Last test_weeks are allocated to test set (e.g. 26 weeks = 6 months).
    """
    train_size = len(df_features) - test_weeks
    
    train = df_features.iloc[:train_size]
    test = df_features.iloc[train_size:]
    
    feature_cols = [
        "lag_1", "lag_2", "lag_4", "lag_8", 
        "rolling_mean_4", "rolling_mean_8", 
        "week_of_year", "month", "year"
    ]
    
    X_train = train[feature_cols]
    y_train = train["sales"]
    
    X_test = test[feature_cols]
    y_test = test["sales"]
    
    return X_train, X_test, y_train, y_test, train, test

def train_and_evaluate_models(X_train, X_test, y_train, y_test):
    """
    Trains Linear Regression, Random Forest, and XGBoost models.
    Returns dictionary of trained models and evaluation metrics comparison dataframe.
    """
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42),
        "XGBoost": XGBRegressor(n_estimators=100, learning_rate=0.05, random_state=42)
    }
    
    results = []
    trained_models = {}
    
    for name, model in models.items():
        # Train
        model.fit(X_train, y_train)
        trained_models[name] = model
        
        # Predict
        preds = model.predict(X_test)
        
        # Evaluate
        rmse = np.sqrt(mean_squared_error(y_test, preds))
        mae = mean_absolute_error(y_test, preds)
        r2 = r2_score(y_test, preds)
        
        results.append({
            "Model": name,
            "RMSE": round(rmse, 2),
            "MAE": round(mae, 2),
            "R² Score": round(r2, 4)
        })
        
    df_metrics = pd.DataFrame(results)
    return trained_models, df_metrics

def forecast_future_sales(best_model, last_known_row, df_features, num_weeks=26):
    """
    Forecasts future sales recursively for the next num_weeks (6 months).
    """
    forecasts = []
    current_date = df_features["date"].max()
    
    # Store sales history to calculate rolling stats recursively
    sales_history = df_features["sales"].tolist()
    dates_history = df_features["date"].tolist()
    
    # Feature columns used for prediction
    feature_cols = [
        "lag_1", "lag_2", "lag_4", "lag_8", 
        "rolling_mean_4", "rolling_mean_8", 
        "week_of_year", "month", "year"
    ]
    
    for i in range(num_weeks):
        # Calculate next date
        next_date = current_date + pd.Timedelta(weeks=1)
        current_date = next_date
        
        # Construct feature vector based on sales history
        lag_1 = sales_history[-1]
        lag_2 = sales_history[-2]
        lag_4 = sales_history[-4]
        lag_8 = sales_history[-8]
        
        rolling_mean_4 = np.mean(sales_history[-4:])
        rolling_mean_8 = np.mean(sales_history[-8:])
        
        week_of_year = int(next_date.isocalendar().week)
        month = next_date.month
        year = next_date.year
        
        X_pred = pd.DataFrame([{
            "lag_1": lag_1,
            "lag_2": lag_2,
            "lag_4": lag_4,
            "lag_8": lag_8,
            "rolling_mean_4": rolling_mean_4,
            "rolling_mean_8": rolling_mean_8,
            "week_of_year": week_of_year,
            "month": month,
            "year": year
        }])
        
        # Predict sales
        pred_sales = max(0.0, float(best_model.predict(X_pred[feature_cols])[0]))
        
        forecasts.append({
            "date": next_date.strftime("%Y-%m-%d"),
            "forecasted_sales": round(pred_sales, 2)
        })
        
        # Append to history for next recursive prediction step
        sales_history.append(pred_sales)
        dates_history.append(next_date)
        
    return pd.DataFrame(forecasts)
