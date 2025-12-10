"""
Train Hourly Forecast Models for All Outlets

This script trains hourly forecasting models for all outlets and saves them.
"""

import sys
import os
from pathlib import Path
from datetime import datetime, timedelta

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Ensure saved directory exists
os.makedirs(project_root / 'backend' / 'ml' / 'models' / 'saved', exist_ok=True)

from backend.ml.models.hourly_forecaster import HourlyForecaster

OUTLET_CODES = ['PP001', 'PP002', 'PP003', 'PP004', 'PP005']


def train_all_outlets():
    """Train hourly forecast models for all outlets."""
    
    print("=" * 80)
    print("HOURLY FORECASTING MODEL TRAINING")
    print("=" * 80)
    print()
    
    results = []
    
    for outlet_code in OUTLET_CODES:
        try:
            print(f"\n{'='*60}")
            print(f"Training hourly forecaster for {outlet_code}")
            print(f"{'='*60}")
            
            # Initialize forecaster
            forecaster = HourlyForecaster(outlet_code)
            
            # Load/generate data (using sample data for now)
            print(f"\n[1/3] Loading hourly data...")
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=180)).strftime('%Y-%m-%d')
            
            df = forecaster.load_hourly_data(start_date, end_date, use_sample=True)
            print(f"✓ Loaded {len(df)} hourly records")
            
            # Train model
            print(f"\n[2/3] Training model...")
            metrics = forecaster.train(df, test_size=72)
            print(f"✓ Model trained")
            print(f"  MAPE: {metrics['test_mape']:.2f}%")
            print(f"  RMSE: ₹{metrics['test_rmse']:,.0f}")
            print(f"  R²: {metrics['test_r2']:.3f}")
            
            # Generate sample forecast
            print(f"\n[3/3] Generating sample forecast...")
            tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            insights = forecaster.predict_day_pattern(tomorrow)
            print(f"✓ Forecast generated for {tomorrow}")
            print(f"  Total day revenue: ₹{insights['summary']['total_day_revenue']:,.0f}")
            print(f"  Peak hour: {insights['summary']['peak_hour_label']} (₹{insights['summary']['peak_revenue']:,.0f})")
            
            # Save model (use absolute path)
            model_path = project_root / 'backend' / 'ml' / 'models' / 'saved' / f'{outlet_code}_hourly.pkl'
            forecaster.save_model(str(model_path))
            print(f"✓ Model saved: {model_path}")
            
            results.append({
                'outlet_code': outlet_code,
                'status': 'success',
                'mape': metrics['test_mape'],
                'rmse': metrics['test_rmse'],
                'r2': metrics['test_r2']
            })
            
            print(f"\n✅ {outlet_code} training complete!")
            
        except Exception as e:
            print(f"\n❌ Failed to train {outlet_code}: {e}")
            import traceback
            traceback.print_exc()
            results.append({
                'outlet_code': outlet_code,
                'status': 'failed',
                'error': str(e)
            })
            continue
    
    # Print summary
    print("\n" + "=" * 80)
    print("TRAINING SUMMARY")
    print("=" * 80)
    print(f"\n{'Outlet':<10} {'Status':<10} {'MAPE':<10} {'RMSE':<15} {'R²':<10}")
    print("-" * 80)
    
    for result in results:
        if result['status'] == 'success':
            print(f"{result['outlet_code']:<10} {'✅ Success':<10} "
                  f"{result['mape']:<10.2f} ₹{result['rmse']:<14,.0f} {result['r2']:<10.3f}")
        else:
            print(f"{result['outlet_code']:<10} {'❌ Failed':<10} {result.get('error', 'Unknown error')}")
    
    successful = sum(1 for r in results if r['status'] == 'success')
    print(f"\n✅ Successfully trained {successful}/{len(OUTLET_CODES)} outlets")
    print("=" * 80)


if __name__ == '__main__':
    train_all_outlets()
