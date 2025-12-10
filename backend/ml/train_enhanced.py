"""
Train Enhanced Forecasting Model (Single Outlet)

Usage:
    python backend/ml/train_enhanced.py --outlet PP001 --features full
    
Author: K2 AI Team
Date: December 2024
"""

import argparse
import sys
import os
from datetime import datetime
import logging

# Add parent directories to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.ml.models.enhanced_forecaster import EnhancedSalesForecaster
from backend.ml.utils.metrics import print_metrics_report
from backend.ml.config import PHASE4_TARGETS, OUTLET_INFO, MODELS_DIR, FORECASTS_DIR

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def train_enhanced_model(outlet_code: str, feature_set: str = 'full'):
    """
    Train enhanced model for single outlet.
    
    Args:
        outlet_code: Outlet ID (e.g., 'PP001')
        feature_set: Feature set to use ('basic', 'weather', 'lag', 'full')
    
    Returns:
        dict: Training results and metrics
    """
    
    print("=" * 70)
    print(f"K2 AI - Enhanced Sales Forecasting Model")
    print(f"Outlet: {outlet_code} ({OUTLET_INFO[outlet_code]['city']})")
    print(f"Feature Set: {feature_set}")
    print("=" * 70)
    
    # Step 1: Initialize
    print("\n[1/7] Initializing Enhanced Forecaster...")
    forecaster = EnhancedSalesForecaster(outlet_code, feature_set=feature_set)
    print(f"✓ Forecaster initialized")
    
    # Step 2: Load data
    print("\n[2/7] Loading data from database...")
    data = forecaster.load_data()
    print(f"✓ Loaded {len(data)} days of data")
    print(f"  Date range: {data['ds'].min()} to {data['ds'].max()}")
    print(f"  Total revenue: ₹{data['y'].sum():,.0f}")
    
    # Step 3: Prepare features
    print("\n[3/7] Engineering features...")
    data = forecaster.prepare_features(data)
    print(f"✓ Features ready: {list(data.columns)}")
    print(f"  Total features: {len(data.columns)}")
    
    # Check for feature issues
    if data.isnull().any().any():
        null_cols = data.columns[data.isnull().any()].tolist()
        print(f"⚠️  Warning: NaN values in columns: {null_cols}")
        print("  Filling with appropriate defaults...")
        data = data.ffill().bfill()
    
    # Step 4: Split data
    print("\n[4/7] Splitting train/test...")
    split_idx = int(len(data) * 0.8)
    train_data = data[:split_idx]
    test_data = data[split_idx:]
    
    print(f"✓ Train: {len(train_data)} days ({train_data['ds'].min()} to {train_data['ds'].max()})")
    print(f"✓ Test:  {len(test_data)} days ({test_data['ds'].min()} to {test_data['ds'].max()})")
    
    # Step 5: Train model
    print("\n[5/7] Training Enhanced Prophet model...")
    print("  This may take 30-90 seconds with all features...")
    
    training_metrics = forecaster.train(train_data)
    
    print(f"✓ Training complete in {training_metrics['training_time']:.1f} seconds")
    print(f"  Training MAPE: {training_metrics['training_mape']:.2f}%")
    
    # Step 6: Validate
    print("\n[6/7] Validating on test set...")
    validation_metrics = forecaster.validate(test_data)
    
    regressors = [r for r in forecaster._get_regressors() if r in test_data.columns]
    predictions = forecaster.model.predict(test_data[['ds'] + regressors])['yhat'].values
    
    print_metrics_report(
        test_data['y'].values,
        predictions,
        f"{outlet_code} Enhanced Prophet"
    )
    
    # Step 7: Feature importance
    print("\n[7/7] Analyzing feature importance...")
    feature_importance = forecaster.analyze_feature_importance()
    
    print("\nTop Features:")
    sorted_features = sorted(
        feature_importance.items(), 
        key=lambda x: x[1], 
        reverse=True
    )[:5]
    for feature, importance in sorted_features:
        print(f"  {feature:<20} {importance:>6.1f}%")
    
    # Generate forecast
    print("\n[8/7] Generating 7-day forecast...")
    forecast = forecaster.predict(periods=7)
    
    # Save everything
    print("\n[9/7] Saving outputs...")
    
    model_path = f'{MODELS_DIR}/{outlet_code}_enhanced.pkl'
    forecaster.save_model(model_path)
    print(f"✓ Model saved: {model_path}")
    
    forecast_path = f'{FORECASTS_DIR}/{outlet_code}_enhanced_forecast.csv'
    forecast.to_csv(forecast_path, index=False)
    print(f"✓ Forecast saved: {forecast_path}")
    
    # Final summary
    print("\n" + "=" * 70)
    print("TRAINING COMPLETE!")
    print("=" * 70)
    print(f"MAPE: {validation_metrics['test_mape']:.2f}%")
    print(f"RMSE: ₹{validation_metrics['test_rmse']:,.0f}")
    print(f"R²:   {validation_metrics['test_r2']:.3f}")
    
    # Compare to Phase 4 targets
    target_mape = PHASE4_TARGETS['mape_per_outlet']
    
    if validation_metrics['test_mape'] < target_mape:
        print(f"✓ Status: EXCELLENT - MAPE below {target_mape}% target")
    else:
        print(f"⚠ Status: NEEDS IMPROVEMENT - MAPE above {target_mape}% target")
    
    print("\nNext 7-day forecast:")
    print(forecast[['ds', 'yhat', 'day_name']].to_string(index=False))
    print("=" * 70)
    
    return {
        'outlet_code': outlet_code,
        'feature_set': feature_set,
        'metrics': validation_metrics,
        'forecast': forecast
    }


def main():
    """Main function with command-line argument parsing."""
    
    parser = argparse.ArgumentParser(
        description='Train Enhanced Forecasting Model'
    )
    parser.add_argument(
        '--outlet',
        type=str,
        required=True,
        help='Outlet code (e.g., PP001)'
    )
    parser.add_argument(
        '--features',
        type=str,
        default='full',
        choices=['basic', 'weather', 'lag', 'full'],
        help='Feature set to use'
    )
    
    args = parser.parse_args()
    
    try:
        results = train_enhanced_model(args.outlet, args.features)
        sys.exit(0)
    except Exception as e:
        logger.error(f"Training failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
