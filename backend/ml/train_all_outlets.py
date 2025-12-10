"""
Train Enhanced Models for All Outlets

Trains separate models for each of the 5 outlets:
- PP001 (Mumbai)
- PP002 (Mumbai)
- PP003 (Delhi)
- PP004 (Bangalore)
- PP005 (Pune)

Usage:
    python backend/ml/train_all_outlets.py
    
Author: K2 AI Team
Date: December 2024
"""

import sys
import os
from datetime import datetime
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

# Add parent directories to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.ml.models.enhanced_forecaster import EnhancedSalesForecaster
from backend.ml.config import ALL_OUTLETS, OUTLET_INFO, PHASE4_TARGETS, MODELS_DIR, FORECASTS_DIR, REPORTS_DIR

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def train_single_outlet(outlet_code: str, feature_set: str = 'full') -> dict:
    """
    Train model for a single outlet (used for parallel execution).
    
    Args:
        outlet_code: Outlet ID
        feature_set: Feature set to use
        
    Returns:
        dict: Training results
    """
    try:
        logger.info(f"Starting training for {outlet_code}...")
        
        # Initialize
        forecaster = EnhancedSalesForecaster(outlet_code, feature_set=feature_set)
        
        # Load and prepare data
        data = forecaster.load_data()
        data = forecaster.prepare_features(data)
        
        # Handle NaN values
        if data.isnull().any().any():
            data = data.ffill().bfill()
        
        # Split
        split_idx = int(len(data) * 0.8)
        train_data = data[:split_idx]
        test_data = data[split_idx:]
        
        # Train
        start_time = datetime.now()
        forecaster.train(train_data)
        training_time = (datetime.now() - start_time).total_seconds()
        
        # Validate
        metrics = forecaster.validate(test_data)
        
        # Generate forecast
        forecast = forecaster.predict(periods=7)
        
        # Save model
        model_path = f'{MODELS_DIR}/{outlet_code}_enhanced.pkl'
        forecaster.save_model(model_path)
        
        # Save forecast
        forecast_path = f'{FORECASTS_DIR}/{outlet_code}_enhanced_forecast.csv'
        forecast.to_csv(forecast_path, index=False)
        
        logger.info(f"✓ {outlet_code} complete - MAPE: {metrics['test_mape']:.2f}%")
        
        return {
            'outlet_code': outlet_code,
            'city': OUTLET_INFO[outlet_code]['city'],
            'mape': metrics['test_mape'],
            'rmse': metrics['test_rmse'],
            'r2': metrics['test_r2'],
            'training_time': training_time,
            'forecast_avg': forecast['yhat'].mean(),
            'status': 'success'
        }
        
    except Exception as e:
        logger.error(f"✗ {outlet_code} failed: {e}")
        return {
            'outlet_code': outlet_code,
            'city': OUTLET_INFO[outlet_code]['city'],
            'status': 'failed',
            'error': str(e)
        }


def train_all_outlets(feature_set: str = 'full', parallel: bool = True):
    """
    Train models for all outlets.
    
    Args:
        feature_set: Feature set to use
        parallel: If True, train outlets in parallel (faster)
        
    Returns:
        pd.DataFrame: Results for all outlets
    """
    
    print("=" * 80)
    print("K2 AI - Multi-Outlet Training")
    print(f"Training {len(ALL_OUTLETS)} outlets with feature set: {feature_set}")
    print("=" * 80)
    
    start_time = datetime.now()
    results = []
    
    if parallel:
        print("\n🚀 Training in PARALLEL mode (faster)...")
        
        with ThreadPoolExecutor(max_workers=3) as executor:
            # Submit all training jobs
            future_to_outlet = {
                executor.submit(train_single_outlet, outlet, feature_set): outlet
                for outlet in ALL_OUTLETS
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_outlet):
                outlet = future_to_outlet[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"Exception for {outlet}: {e}")
                    results.append({
                        'outlet_code': outlet,
                        'status': 'failed',
                        'error': str(e)
                    })
    
    else:
        print("\n⏱️  Training in SEQUENTIAL mode (slower but more stable)...")
        
        for i, outlet in enumerate(ALL_OUTLETS, 1):
            print(f"\n[{i}/{len(ALL_OUTLETS)}] Training {outlet}...")
            result = train_single_outlet(outlet, feature_set)
            results.append(result)
    
    total_time = (datetime.now() - start_time).total_seconds()
    
    # Create results DataFrame
    df_results = pd.DataFrame(results)
    
    # Print summary
    print("\n" + "=" * 80)
    print("TRAINING SUMMARY")
    print("=" * 80)
    
    # Overall stats
    successful = df_results[df_results['status'] == 'success']
    failed = df_results[df_results['status'] == 'failed']
    
    print(f"\nOutlets trained: {len(successful)}/{len(ALL_OUTLETS)}")
    print(f"Total time: {total_time:.1f} seconds")
    print(f"Average time per outlet: {total_time/len(ALL_OUTLETS):.1f} seconds")
    
    if len(failed) > 0:
        print(f"\n⚠️  Failed outlets: {list(failed['outlet_code'])}")
        for _, row in failed.iterrows():
            print(f"  {row['outlet_code']}: {row['error']}")
    
    # Performance table
    if len(successful) > 0:
        print("\n" + "-" * 80)
        print(f"{'Outlet':<10} {'City':<12} {'MAPE':<10} {'RMSE':<15} {'R²':<10} {'Status':<10}")
        print("-" * 80)
        
        for _, row in successful.iterrows():
            status_icon = "✓" if row['mape'] < PHASE4_TARGETS['mape_per_outlet'] else "⚠️"
            print(
                f"{row['outlet_code']:<10} "
                f"{row['city']:<12} "
                f"{row['mape']:>6.2f}%   "
                f"₹{row['rmse']:>10,.0f}   "
                f"{row['r2']:>6.3f}    "
                f"{status_icon}"
            )
        
        print("-" * 80)
        
        # Aggregate stats
        print("\nAGGREGATE STATISTICS:")
        print(f"  Average MAPE:  {successful['mape'].mean():.2f}%")
        print(f"  Best MAPE:     {successful['mape'].min():.2f}% ({successful.loc[successful['mape'].idxmin(), 'outlet_code']})")
        print(f"  Worst MAPE:    {successful['mape'].max():.2f}% ({successful.loc[successful['mape'].idxmax(), 'outlet_code']})")
        print(f"  Average RMSE:  ₹{successful['rmse'].mean():,.0f}")
        print(f"  Average R²:    {successful['r2'].mean():.3f}")
        
        # Check targets
        print("\nTARGET ACHIEVEMENT:")
        avg_mape = successful['mape'].mean()
        target_mape = PHASE4_TARGETS['average_mape']
        
        if avg_mape < target_mape:
            print(f"  ✓ Average MAPE ({avg_mape:.2f}%) < Target ({target_mape}%)")
        else:
            print(f"  ✗ Average MAPE ({avg_mape:.2f}%) > Target ({target_mape}%)")
        
        outlets_meeting_target = len(successful[successful['mape'] < PHASE4_TARGETS['mape_per_outlet']])
        print(f"  ✓ {outlets_meeting_target}/{len(successful)} outlets meet individual target")
    
    # Save results
    results_path = f'{REPORTS_DIR}/outlet_performance_report.csv'
    df_results.to_csv(results_path, index=False)
    print(f"\n✓ Results saved: {results_path}")
    
    # Save comparison CSV
    if len(successful) > 0:
        comparison_path = f'{FORECASTS_DIR}/all_outlets_comparison.csv'
        
        # Load all forecasts and combine
        all_forecasts = []
        for outlet in successful['outlet_code']:
            forecast = pd.read_csv(f'{FORECASTS_DIR}/{outlet}_enhanced_forecast.csv')
            forecast['outlet_code'] = outlet
            forecast['city'] = OUTLET_INFO[outlet]['city']
            all_forecasts.append(forecast)
        
        df_comparison = pd.concat(all_forecasts, ignore_index=True)
        df_comparison.to_csv(comparison_path, index=False)
        print(f"✓ Comparison saved: {comparison_path}")
    
    print("=" * 80)
    
    return df_results


def main():
    """Main function."""
    
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Train Enhanced Models for All Outlets'
    )
    parser.add_argument(
        '--features',
        type=str,
        default='full',
        choices=['basic', 'weather', 'lag', 'full'],
        help='Feature set to use'
    )
    parser.add_argument(
        '--sequential',
        action='store_true',
        help='Train sequentially instead of in parallel'
    )
    
    args = parser.parse_args()
    
    try:
        results = train_all_outlets(
            feature_set=args.features,
            parallel=not args.sequential
        )
        
        # Check if all outlets succeeded
        if (results['status'] == 'success').all():
            print("\n🎉 All outlets trained successfully!")
            sys.exit(0)
        else:
            print("\n⚠️  Some outlets failed. Check logs above.")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"Training failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
