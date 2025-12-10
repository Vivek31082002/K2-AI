"""
Train Menu Item Forecast Models for All Outlets

This script trains menu item forecasting models for all outlets and saves them.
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

from backend.ml.models.menu_forecaster import MenuItemForecaster

OUTLET_CODES = ['PP001', 'PP002', 'PP003', 'PP004', 'PP005']


def train_all_outlets():
    """Train menu item forecast models for all outlets."""
    
    print("=" * 80)
    print("MENU ITEM FORECASTING MODEL TRAINING")
    print("=" * 80)
    print()
    
    results = []
    
    for outlet_code in OUTLET_CODES:
        try:
            print(f"\n{'='*60}")
            print(f"Training menu item forecaster for {outlet_code}")
            print(f"{'='*60}")
            
            # Initialize forecaster
            forecaster = MenuItemForecaster(outlet_code)
            
            # Load/generate data
            print(f"\n[1/4] Loading menu item data...")
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=180)).strftime('%Y-%m-%d')
            
            df = forecaster.load_item_data(start_date, end_date, use_sample=True)
            print(f"✓ Loaded {len(df)} item-day records")
            print(f"  Items: {df['item_id'].nunique()}")
            print(f"  Categories: {df['category'].nunique()}")
            
            # Train models
            print(f"\n[2/4] Training models for top 15 items...")
            metrics = forecaster.train(df, train_top_n=15)
            print(f"✓ Models trained: {metrics['items_trained']} items")
            print(f"  Training time: {metrics['train_time']:.1f}s")
            if metrics['items_failed'] > 0:
                print(f"  Failed: {metrics['items_failed']} items")
            
            # Generate sample forecast
            print(f"\n[3/4] Generating sample forecast...")
            predictions = forecaster.predict_all_items(periods=7)
            print(f"✓ Forecast generated: {len(predictions)} item-days")
            
            # Show insights
            insights = forecaster.generate_menu_insights(predictions)
            print(f"  Total predicted quantity: {insights['total_predicted_quantity']}")
            print(f"  Top item: {list(insights['top_items'].keys())[0][0] if insights['top_items'] else 'N/A'}")
            
            # Save models
            model_path = project_root / 'backend' / 'ml' / 'models' / 'saved' / f'{outlet_code}_menu.pkl'
            forecaster.save_models(str(model_path))
            print(f"✓ Model saved: {model_path}")
            
            results.append({
                'outlet_code': outlet_code,
                'status': 'success',
                'items_trained': metrics['items_trained'],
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
    print(f"\n{'Outlet':<10} {'Status':<10} {'Items Trained':<15} {'Time (s)':<10}")
    print("-" * 80)
    
    for result in results:
        if result['status'] == 'success':
            print(f"{result['outlet_code']:<10} {'✅ Success':<10} "
                  f"{result['items_trained']:<15} {result['train_time']:<10.1f}")
        else:
            print(f"{result['outlet_code']:<10} {'❌ Failed':<10} {result.get('error', 'Unknown error')}")
    
    successful = sum(1 for r in results if r['status'] == 'success')
    print(f"\n✅ Successfully trained {successful}/{len(OUTLET_CODES)} outlets")
    print("=" * 80)


if __name__ == '__main__':
    train_all_outlets()
