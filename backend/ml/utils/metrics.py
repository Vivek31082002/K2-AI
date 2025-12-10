"""
Evaluation Metrics for ML Models
Contains functions to calculate forecast accuracy metrics
"""

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def calculate_mape(actual, predicted):
    """
    Calculate Mean Absolute Percentage Error (MAPE)
    
    Args:
        actual: Array of actual values
        predicted: Array of predicted values
    
    Returns:
        MAPE as percentage (0-100)
        
    Raises:
        ValueError: If arrays have different lengths
    """
    actual = np.array(actual)
    predicted = np.array(predicted)
    
    if len(actual) != len(predicted):
        raise ValueError("Arrays must have same length")
    
    # Avoid division by zero
    mask = actual != 0
    if not mask.any():
        return np.nan
    
    mape = np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100
    return round(mape, 2)


def calculate_rmse(actual, predicted):
    """
    Calculate Root Mean Squared Error (RMSE)
    
    Args:
        actual: Array of actual values
        predicted: Array of predicted values
    
    Returns:
        RMSE as float (in rupees)
        
    Raises:
        ValueError: If arrays have different lengths
    """
    actual = np.array(actual)
    predicted = np.array(predicted)
    
    if len(actual) != len(predicted):
        raise ValueError("Arrays must have same length")
    
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    return round(rmse, 2)


def calculate_r2(actual, predicted):
    """
    Calculate R² score
    
    Args:
        actual: Array of actual values
        predicted: Array of predicted values
    
    Returns:
        R² score as float (0-1)
        
    Raises:
        ValueError: If arrays have different lengths
    """
    actual = np.array(actual)
    predicted = np.array(predicted)
    
    if len(actual) != len(predicted):
        raise ValueError("Arrays must have same length")
    
    r2 = r2_score(actual, predicted)
    return round(r2, 4)


def calculate_smape(y_true, y_pred):
    """
    Calculate Symmetric Mean Absolute Percentage Error (sMAPE)
    
    Args:
        y_true: Actual values
        y_pred: Predicted values
    
    Returns:
        sMAPE as percentage
    """
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    
    denominator = (np.abs(y_true) + np.abs(y_pred)) / 2
    mask = denominator != 0
    
    if not mask.any():
        return np.nan
    
    return np.mean(np.abs(y_true[mask] - y_pred[mask]) / denominator[mask]) * 100


def calculate_all_metrics(y_true, y_pred):
    """
    Calculate all forecast accuracy metrics
    
    Args:
        y_true: Actual values
        y_pred: Predicted values
    
    Returns:
        Dictionary of metrics
    """
    metrics = {
        'MAE': mean_absolute_error(y_true, y_pred),
        'RMSE': np.sqrt(mean_squared_error(y_true, y_pred)),
        'MAPE': calculate_mape(y_true, y_pred),
        'sMAPE': calculate_smape(y_true, y_pred),
        'R2': r2_score(y_true, y_pred),
        'Mean_Actual': np.mean(y_true),
        'Mean_Predicted': np.mean(y_pred),
    }
    
    return metrics


def print_metrics(metrics):
    """Pretty print metrics dictionary"""
    print("\n" + "="*50)
    print("FORECAST ACCURACY METRICS")
    print("="*50)
    print(f"  MAE:        {metrics['MAE']:,.2f}")
    print(f"  RMSE:       {metrics['RMSE']:,.2f}")
    print(f"  MAPE:       {metrics['MAPE']:.2f}%")
    print(f"  sMAPE:      {metrics['sMAPE']:.2f}%")
    print(f"  R² Score:   {metrics['R2']:.4f}")
    print(f"  Mean Actual:    {metrics['Mean_Actual']:,.2f}")
    print(f"  Mean Predicted: {metrics['Mean_Predicted']:,.2f}")
    print("="*50 + "\n")


def print_metrics_report(actual, predicted, model_name="Model"):
    """
    Pretty prints all metrics in formatted table
    
    Args:
        actual: Array of actual values
        predicted: Array of predicted values
        model_name: Name of the model for display
    """
    actual = np.array(actual)
    predicted = np.array(predicted)
    
    mape = calculate_mape(actual, predicted)
    rmse = calculate_rmse(actual, predicted)
    r2 = calculate_r2(actual, predicted)
    mean_actual = np.mean(actual)
    mean_predicted = np.mean(predicted)
    
    # Determine MAPE status
    if mape < 10:
        mape_status = "✓ Excellent"
    elif mape < 15:
        mape_status = "✓ Good"
    elif mape < 25:
        mape_status = "✓ Acceptable"
    else:
        mape_status = "⚠ Needs Improvement"
    
    # Format numbers with Indian currency style
    def format_currency(value):
        return f"₹{value:,.0f}"
    
    # Print formatted table
    print("\n" + "╔" + "═" * 46 + "╗")
    print(f"║  Model Performance: {model_name:<25} ║")
    print("╠" + "═" * 46 + "╣")
    print(f"║  MAPE:           {mape:>6.1f}%  {mape_status:<20} ║")
    print(f"║  RMSE:           {format_currency(rmse):>15}                    ║")
    print(f"║  R² Score:       {r2:>6.4f}                          ║")
    print(f"║  Mean Actual:    {format_currency(mean_actual):>15}                    ║")
    print(f"║  Mean Predicted: {format_currency(mean_predicted):>15}                    ║")
    print("╚" + "═" * 46 + "╝")


def compare_predictions(actual, predicted, dates):
    """
    Returns pandas DataFrame with date, actual, predicted, error
    
    Args:
        actual: Array of actual values
        predicted: Array of predicted values
        dates: Array of dates (can be datetime or string)
    
    Returns:
        pd.DataFrame with columns: date, actual, predicted, error, pct_error
    """
    actual = np.array(actual)
    predicted = np.array(predicted)
    dates = pd.to_datetime(dates)
    
    if len(actual) != len(predicted) or len(actual) != len(dates):
        raise ValueError("All arrays must have same length")
    
    error = predicted - actual
    pct_error = np.where(actual != 0, (error / actual) * 100, np.nan)
    
    df = pd.DataFrame({
        'date': dates,
        'actual': actual,
        'predicted': predicted,
        'error': error,
        'pct_error': pct_error
    })
    
    return df
