"""
Training script for Simple Sales Forecasting Model

Usage:
    python backend/ml/train_simple.py

What it does:
    1. Loads data for PP001
    2. Splits into train/test (80/20)
    3. Trains Prophet model
    4. Validates on test set
    5. Saves model to disk
    6. Prints metrics report
    7. Generates forecast plot
"""

import sys
import os
import time
from datetime import datetime

from backend.ml.models.simple_forecaster import SimpleSalesForecaster
from backend.ml.utils.metrics import print_metrics_report
from backend.ml.config import PATHS, TARGET_METRICS, MODEL_CONFIG


def main():
    """Main training function"""
    # 1. Initialize
    print("=" * 60)
    print("K2 AI - Simple Sales Forecasting Model")
    print("Outlet: PP001 (Mumbai)")
    print("=" * 60)
    
    forecaster = None
    
    try:
        # 2. Load data
        print("\n[1/6] Loading data from database...")
        forecaster = SimpleSalesForecaster('PP001')
        data = forecaster.load_data()
        print(f"✓ Loaded {len(data)} days of data")
        print(f"  Date range: {data['ds'].min().date()} to {data['ds'].max().date()}")
        print(f"  Total revenue: ₹{data['y'].sum():,.0f}")
        
        # 3. Prepare features
        print("\n[2/6] Preparing features...")
        data = forecaster.prepare_features(data)
        print(f"✓ Features ready: {list(data.columns)}")
        print(f"  Weekend days: {data['is_weekend'].sum()}")
        print(f"  Holiday days: {data['is_holiday'].sum()}")
        
        # 4. Split data
        print("\n[3/6] Splitting train/test...")
        split_idx = int(len(data) * (1 - MODEL_CONFIG['test_size']))
        train_data = data[:split_idx].copy()
        test_data = data[split_idx:].copy()
        print(f"✓ Train: {len(train_data)} days ({train_data['ds'].min().date()} to {train_data['ds'].max().date()})")
        print(f"✓ Test: {len(test_data)} days ({test_data['ds'].min().date()} to {test_data['ds'].max().date()})")
        
        # 5. Train model
        print("\n[4/6] Training Prophet model...")
        print("  This may take 30-60 seconds...")
        start_time = time.time()
        metrics = forecaster.train(train_data)
        training_time = time.time() - start_time
        print(f"✓ Training complete in {training_time:.1f} seconds")
        print(f"  Training MAPE: {metrics['mape']:.2f}%")
        
        # 6. Validate
        print("\n[5/6] Validating on test set...")
        validation_metrics = forecaster.validate(test_data)
        print_metrics_report(
            validation_metrics['actual'],
            validation_metrics['predictions'],
            'PP001 Simple Prophet'
        )
        
        # 7. Generate forecast
        print("\n[6/6] Generating 7-day forecast...")
        forecast = forecaster.predict(periods=MODEL_CONFIG['forecast_horizon'])
        
        # 8. Save everything
        model_path = os.path.join(PATHS['models'], 'PP001_simple.pkl')
        forecaster.save_model(model_path)
        
        forecast_path = os.path.join(PATHS['forecasts'], 'PP001_7day_forecast.csv')
        os.makedirs(os.path.dirname(forecast_path), exist_ok=True)
        forecast.to_csv(forecast_path, index=False)
        print(f"✓ Forecast saved: {forecast_path}")
        
        plot_path = os.path.join(PATHS['plots'], 'PP001_forecast.png')
        forecaster.plot_forecast(forecast, save_path=plot_path)
        
        # 9. Final summary
        print("\n" + "=" * 60)
        print("TRAINING COMPLETE!")
        print("=" * 60)
        print(f"MAPE: {validation_metrics['mape']:.2f}%")
        
        if validation_metrics['mape'] < TARGET_METRICS['mape_excellent']:
            print("✓ Status: EXCELLENT - Ready for production")
        elif validation_metrics['mape'] < TARGET_METRICS['mape_good']:
            print("✓ Status: GOOD - Ready for production")
        elif validation_metrics['mape'] < TARGET_METRICS['mape_acceptable']:
            print("✓ Status: ACCEPTABLE - Can proceed to Phase 4")
        else:
            print("⚠ Status: NEEDS IMPROVEMENT - Review data quality")
        
        print("\nNext 7-day forecast:")
        forecast_display = forecast[['ds', 'yhat', 'day_name']].copy()
        forecast_display['yhat'] = forecast_display['yhat'].apply(lambda x: f"₹{x:,.0f}")
        forecast_display.columns = ['Date', 'Predicted Revenue', 'Day']
        print(forecast_display.to_string(index=False))
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error during training: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        if forecaster:
            forecaster.close()


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
