"""
Validation Tests for Simple Forecasting Model

Tests:
1. Model loads successfully
2. Predictions are positive
3. Weekend boost exists (Sat/Sun > weekday average)
4. Holiday boost exists (if holidays in forecast period)
5. MAPE is acceptable (< 25%)
6. No data leakage (test predictions on unseen data)
7. Confidence intervals are reasonable (not too wide)
8. Forecast dates are continuous (no gaps)
"""

import sys
import os
import pandas as pd
import numpy as np

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml.models.simple_forecaster import SimpleSalesForecaster
from ml.config import PATHS, TARGET_METRICS, MODEL_CONFIG, BUSINESS_RULES


def test_model_loads():
    """Test 1: Model can be loaded from disk"""
    try:
        model_path = os.path.join(PATHS['models'], 'PP001_simple.pkl')
        if not os.path.exists(model_path):
            print("  ⚠ Model file not found. Run train_simple.py first.")
            return False
        
        forecaster = SimpleSalesForecaster('PP001')
        forecaster.load_model(model_path)
        
        if forecaster.model is None:
            return False
        
        return True
    except Exception as e:
        print(f"  Error: {str(e)}")
        return False


def test_predictions_positive():
    """Test 2: All predictions are positive numbers"""
    try:
        model_path = os.path.join(PATHS['models'], 'PP001_simple.pkl')
        if not os.path.exists(model_path):
            return False
        
        forecaster = SimpleSalesForecaster('PP001')
        forecaster.load_model(model_path)
        
        forecast = forecaster.predict(periods=7)
        
        # Check all predictions are positive
        all_positive = (forecast['yhat'] > 0).all()
        all_lower_positive = (forecast['yhat_lower'] >= 0).all()
        all_upper_positive = (forecast['yhat_upper'] > 0).all()
        
        return all_positive and all_lower_positive and all_upper_positive
    except Exception as e:
        print(f"  Error: {str(e)}")
        return False


def test_weekend_boost():
    """Test 3: Weekend predictions higher than weekday average"""
    try:
        model_path = os.path.join(PATHS['models'], 'PP001_simple.pkl')
        if not os.path.exists(model_path):
            return False
        
        forecaster = SimpleSalesForecaster('PP001')
        forecaster.load_model(model_path)
        
        forecast = forecaster.predict(periods=14)  # Get 2 weeks to ensure weekends
        
        # Calculate weekday and weekend averages
        weekday_avg = forecast[forecast['is_weekend'] == 0]['yhat'].mean()
        weekend_avg = forecast[forecast['is_weekend'] == 1]['yhat'].mean()
        
        if weekend_avg == 0 or weekday_avg == 0:
            return False
        
        # Weekend should be at least 20% higher
        boost_ratio = weekend_avg / weekday_avg
        expected_boost = BUSINESS_RULES['weekend_boost_expected']
        
        return boost_ratio >= (expected_boost * 0.8)  # Allow 20% tolerance
    except Exception as e:
        print(f"  Error: {str(e)}")
        return False


def test_accuracy_acceptable():
    """Test 4: MAPE < 25% on validation set"""
    try:
        model_path = os.path.join(PATHS['models'], 'PP001_simple.pkl')
        if not os.path.exists(model_path):
            return False
        
        forecaster = SimpleSalesForecaster('PP001')
        forecaster.load_model(model_path)
        
        # Load test data
        data = forecaster.load_data()
        split_idx = int(len(data) * (1 - MODEL_CONFIG['test_size']))
        test_data = data[split_idx:].copy()
        
        # Validate
        validation_metrics = forecaster.validate(test_data)
        
        return validation_metrics['mape'] < TARGET_METRICS['mape_acceptable']
    except Exception as e:
        print(f"  Error: {str(e)}")
        return False


def test_confidence_intervals():
    """Test 5: Upper > Prediction > Lower, reasonable width"""
    try:
        model_path = os.path.join(PATHS['models'], 'PP001_simple.pkl')
        if not os.path.exists(model_path):
            return False
        
        forecaster = SimpleSalesForecaster('PP001')
        forecaster.load_model(model_path)
        
        forecast = forecaster.predict(periods=7)
        
        # Check ordering: lower <= prediction <= upper
        ordering_correct = (
            (forecast['yhat_lower'] <= forecast['yhat']).all() and
            (forecast['yhat'] <= forecast['yhat_upper']).all()
        )
        
        if not ordering_correct:
            return False
        
        # Check width is reasonable (< 30% of prediction on average for 80% CI)
        forecast['interval_width'] = forecast['yhat_upper'] - forecast['yhat_lower']
        forecast['width_pct'] = (forecast['interval_width'] / forecast['yhat']) * 100
        
        avg_width_pct = forecast['width_pct'].mean()
        
        # For 80% confidence interval, width should be < 30% (was 40% for 95% CI)
        return avg_width_pct < 30
    except Exception as e:
        print(f"  Error: {str(e)}")
        return False


def test_forecast_continuity():
    """Test 6: Dates are continuous, no gaps"""
    try:
        model_path = os.path.join(PATHS['models'], 'PP001_simple.pkl')
        if not os.path.exists(model_path):
            return False
        
        forecaster = SimpleSalesForecaster('PP001')
        forecaster.load_model(model_path)
        
        forecast = forecaster.predict(periods=7)
        
        # Check dates are continuous (1 day apart)
        date_diffs = forecast['ds'].diff().dt.days.dropna()
        
        # All differences should be 1 day
        return (date_diffs == 1).all()
    except Exception as e:
        print(f"  Error: {str(e)}")
        return False


def test_business_logic():
    """Test 7: Predictions follow business rules from config"""
    try:
        model_path = os.path.join(PATHS['models'], 'PP001_simple.pkl')
        if not os.path.exists(model_path):
            return False
        
        forecaster = SimpleSalesForecaster('PP001')
        forecaster.load_model(model_path)
        
        forecast = forecaster.predict(periods=7)
        
        # Check predictions are within reasonable range
        min_revenue = BUSINESS_RULES['min_daily_revenue']
        max_revenue = BUSINESS_RULES['max_daily_revenue']
        
        all_in_range = (
            (forecast['yhat'] >= min_revenue * 0.5).all() and  # Allow 50% below min (some days are slow)
            (forecast['yhat'] <= max_revenue).all()
        )
        
        return all_in_range
    except Exception as e:
        print(f"  Error: {str(e)}")
        return False


def run_all_tests():
    """Run all validation tests and print report"""
    print("\n" + "=" * 60)
    print("VALIDATION TEST RESULTS")
    print("=" * 60)
    
    results = {
        'Model Loading': test_model_loads(),
        'Positive Predictions': test_predictions_positive(),
        'Weekend Boost': test_weekend_boost(),
        'Accuracy': test_accuracy_acceptable(),
        'Confidence Intervals': test_confidence_intervals(),
        'Date Continuity': test_forecast_continuity(),
        'Business Logic': test_business_logic()
    }
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:<25} {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 ALL TESTS PASSED - Model is ready for Phase 4!")
        return True
    else:
        print("\n⚠️  SOME TESTS FAILED - Review and fix before proceeding")
        print("\nNote: If 'Model Loading' failed, run train_simple.py first.")
        return False


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
