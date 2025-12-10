"""
Train Channel Forecast Models for All Outlets

This script trains channel forecasting models for all outlets and saves them.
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

from backend.ml.models.channel_forecaster import ChannelForecaster

OUTLET_CODES = ['PP001', 'PP002', 'PP003', 'PP004', 'PP005']


def train_all_outlets():
    """Train channel forecast models for all outlets."""
    
    print("=" * 80)
    print("CHANNEL FORECASTING MODEL TRAINING")
    print("=" * 80)
    print()
    
    results = []
    
    for outlet_code in OUTLET_CODES:
        try:
            print(f"\n{'='*60}")
            print(f"Training channel forecaster for {outlet_code}")
            print(f"{'='*60}")
            
            # Initialize forecaster
            forecaster = ChannelForecaster(outlet_code)
            
            # Load/generate data
            print(f"\n[1/5] Loading channel data...")
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=180)).strftime('%Y-%m-%d')
            
            df = forecaster.load_channel_data(start_date, end_date, use_sample=True)
            print(f"✓ Loaded {len(df)} channel-day records")
            print(f"  Channels: {df['channel'].unique().tolist()}")
            
            # Train models
            print(f"\n[2/5] Training models for all channels...")
            metrics = forecaster.train(df)
            print(f"✓ Models trained: {metrics['channels_trained']} channels")
            print(f"  Training time: {metrics['train_time']:.1f}s")
            if metrics['channels_failed'] > 0:
                print(f"  Failed: {metrics['channels_failed']} channels")
            
            # Generate sample forecast
            print(f"\n[3/5] Generating sample forecast...")
            predictions = forecaster.predict_all_channels(periods=7)
            predictions = forecaster.calculate_channel_mix(predictions)
            print(f"✓ Forecast generated: {len(predictions)} channel-days")
            
            # Show insights
            trends = forecaster.analyze_channel_trends(predictions)
            insights = forecaster.generate_insights(predictions, trends)
            print(f"  Total predicted revenue: ₹{insights['total_predicted_revenue']:,.0f}")
            print(f"  Dominant channel: {insights['dominant_channel']} ({insights['dominant_percentage']:.1f}%)")
            
            # Save models
            model_path = project_root / 'backend' / 'ml' / 'models' / 'saved' / f'{outlet_code}_channel.pkl'
            forecaster.save_models(str(model_path))
            print(f"✓ Model saved: {model_path}")
            
            results.append({
                'outlet_code': outlet_code,
                'status': 'success',
                'channels_trained': metrics['channels_trained'],
                'train_time': metrics['train_time']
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
    print(f"\n{'Outlet':<10} {'Status':<10} {'Channels Trained':<18} {'Time (s)':<10}")
    print("-" * 80)
    
    for result in results:
        if result['status'] == 'success':
            print(f"{result['outlet_code']:<10} {'✅ Success':<10} "
                  f"{result['channels_trained']:<18} {result['train_time']:<10.1f}")
        else:
            print(f"{result['outlet_code']:<10} {'❌ Failed':<10} {result.get('error', 'Unknown error')}")
    
    successful = sum(1 for r in results if r['status'] == 'success')
    print(f"\n✅ Successfully trained {successful}/{len(OUTLET_CODES)} outlets")
    print("=" * 80)


if __name__ == '__main__':
    train_all_outlets()
