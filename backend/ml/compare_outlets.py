"""
Multi-Outlet Comparison Tool

Compares performance across all 5 outlets:
- Performance metrics
- Forecast comparison
- Best practices identification
- Visualizations

Usage:
    python backend/ml/compare_outlets.py
    
Author: K2 AI Team
Date: December 2024
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import logging
import sys
import os

# Add parent directories to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.ml.config import ALL_OUTLETS, OUTLET_INFO, FORECASTS_DIR, REPORTS_DIR, PLOTS_DIR
from backend.ml.utils.visualization import (
    plot_outlet_comparison,
    plot_performance_summary
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_all_results():
    """Load training results for all outlets."""
    
    results_path = f'{REPORTS_DIR}/outlet_performance_report.csv'
    
    try:
        df = pd.read_csv(results_path)
        logger.info(f"✓ Loaded results for {len(df)} outlets")
        return df
    except FileNotFoundError:
        logger.error("Results file not found. Run train_all_outlets.py first!")
        return None


def compare_forecasts():
    """Compare 7-day forecasts across all outlets."""
    
    print("\n" + "=" * 70)
    print("FORECAST COMPARISON (Next 7 Days)")
    print("=" * 70)
    
    all_forecasts = []
    
    for outlet in ALL_OUTLETS:
        forecast_path = f'{FORECASTS_DIR}/{outlet}_enhanced_forecast.csv'
        
        try:
            forecast = pd.read_csv(forecast_path)
            forecast['ds'] = pd.to_datetime(forecast['ds'])
            forecast['outlet_code'] = outlet
            forecast['city'] = OUTLET_INFO[outlet]['city']
            all_forecasts.append(forecast)
        except FileNotFoundError:
            logger.warning(f"Forecast not found for {outlet}")
    
    if not all_forecasts:
        print("✗ No forecasts found!")
        return None
    
    df_all = pd.concat(all_forecasts, ignore_index=True)
    
    # Summary by date
    summary = df_all.groupby('ds').agg({
        'yhat': ['mean', 'min', 'max', 'std']
    }).round(0)
    
    summary.columns = ['Avg', 'Min', 'Max', 'Std Dev']
    
    print("\nDaily Forecast Summary (All Outlets Combined):")
    print("-" * 70)
    print(summary.to_string())
    
    # Weekly total
    total_forecast = df_all.groupby('outlet_code')['yhat'].sum()
    
    print("\n\nWeekly Total Forecast by Outlet:")
    print("-" * 70)
    for outlet, total in total_forecast.sort_values(ascending=False).items():
        city = OUTLET_INFO[outlet]['city']
        print(f"{outlet} ({city:<12})  ₹{total:>12,.0f}")
    
    print("-" * 70)
    print(f"{'TOTAL (All Outlets)':<25}  ₹{total_forecast.sum():>12,.0f}")
    print("=" * 70)
    
    # Create comparison visualization
    create_forecast_comparison_chart(df_all)
    
    return df_all


def create_forecast_comparison_chart(df_all: pd.DataFrame):
    """Create multi-outlet forecast comparison chart."""
    
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    
    # Plot 1: Individual outlet forecasts
    for outlet in ALL_OUTLETS:
        outlet_data = df_all[df_all['outlet_code'] == outlet]
        if len(outlet_data) > 0:
            axes[0].plot(
                outlet_data['ds'], 
                outlet_data['yhat'], 
                marker='o',
                label=f"{outlet} ({OUTLET_INFO[outlet]['city']})"
            )
    
    axes[0].set_xlabel('Date')
    axes[0].set_ylabel('Predicted Revenue (₹)')
    axes[0].set_title('7-Day Forecast Comparison (All Outlets)')
    axes[0].legend()
    axes[0].grid(alpha=0.3)
    axes[0].tick_params(axis='x', rotation=45)
    
    # Plot 2: Stacked area chart
    pivot_data = df_all.pivot(index='ds', columns='outlet_code', values='yhat')
    pivot_data.plot(kind='area', stacked=True, ax=axes[1], alpha=0.7)
    
    axes[1].set_xlabel('Date')
    axes[1].set_ylabel('Total Predicted Revenue (₹)')
    axes[1].set_title('Combined Revenue Forecast (Stacked)')
    axes[1].legend(title='Outlet', bbox_to_anchor=(1.05, 1))
    axes[1].grid(alpha=0.3)
    axes[1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    
    save_path = f'{PLOTS_DIR}/multi_outlet_forecast_comparison.png'
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    logger.info(f"✓ Forecast comparison saved: {save_path}")
    
    plt.close()


def identify_best_practices(results_df: pd.DataFrame):
    """Identify best performing outlet and extract insights."""
    
    print("\n" + "=" * 70)
    print("BEST PRACTICES ANALYSIS")
    print("=" * 70)
    
    df = results_df[results_df['status'] == 'success'].copy()
    
    if len(df) == 0:
        print("✗ No successful outlets to analyze")
        return
    
    # Best MAPE
    best_mape = df.loc[df['mape'].idxmin()]
    print(f"\n🏆 BEST ACCURACY:")
    print(f"  Outlet: {best_mape['outlet_code']} ({best_mape['city']})")
    print(f"  MAPE: {best_mape['mape']:.2f}%")
    print(f"  RMSE: ₹{best_mape['rmse']:,.0f}")
    print(f"  R²: {best_mape['r2']:.3f}")
    
    # Best R²
    best_r2 = df.loc[df['r2'].idxmax()]
    print(f"\n📈 BEST MODEL FIT:")
    print(f"  Outlet: {best_r2['outlet_code']} ({best_r2['city']})")
    print(f"  R²: {best_r2['r2']:.3f}")
    print(f"  MAPE: {best_r2['mape']:.2f}%")
    
    # Fastest training
    fastest = df.loc[df['training_time'].idxmin()]
    print(f"\n⚡ FASTEST TRAINING:")
    print(f"  Outlet: {fastest['outlet_code']} ({fastest['city']})")
    print(f"  Time: {fastest['training_time']:.1f} seconds")
    
    # Outlet needing improvement
    if df['mape'].max() > 15:
        needs_improvement = df.loc[df['mape'].idxmax()]
        print(f"\n⚠️  NEEDS IMPROVEMENT:")
        print(f"  Outlet: {needs_improvement['outlet_code']} ({needs_improvement['city']})")
        print(f"  MAPE: {needs_improvement['mape']:.2f}% (target: < 15%)")
        print(f"  Recommendation: Review data quality, try additional features")
    
    # City-level analysis
    print(f"\n🌆 CITY PERFORMANCE:")
    city_stats = df.groupby('city').agg({
        'mape': 'mean',
        'rmse': 'mean',
        'r2': 'mean'
    }).round(2)
    
    city_stats = city_stats.sort_values('mape')
    print(city_stats.to_string())
    
    print("=" * 70)


def generate_comparison_report():
    """Generate comprehensive comparison report."""
    
    print("\n" + "=" * 70)
    print("MULTI-OUTLET COMPARISON REPORT")
    print("=" * 70)
    
    # Load results
    results = load_all_results()
    
    if results is None:
        print("✗ Cannot generate report - no results found")
        return
    
    # Performance analysis
    print("\n[1/4] Performance Analysis...")
    df = results[results['status'] == 'success']
    
    print(f"\nOutlets trained: {len(df)}/{len(ALL_OUTLETS)}")
    print(f"Success rate: {len(df)/len(ALL_OUTLETS)*100:.0f}%")
    
    # Create performance plots
    print("\n[2/4] Creating performance visualizations...")
    plot_outlet_comparison(results, f'{PLOTS_DIR}/outlet_comparison.png')
    plot_performance_summary(results, f'{PLOTS_DIR}/performance_summary.png')
    print("✓ Visualizations created")
    
    # Compare forecasts
    print("\n[3/4] Comparing forecasts...")
    forecast_data = compare_forecasts()
    
    # Identify best practices
    print("\n[4/4] Identifying best practices...")
    identify_best_practices(results)
    
    # Save comprehensive report
    report_path = f'{REPORTS_DIR}/phase4_multi_outlet_report.txt'
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write("K2 AI - Phase 4 Multi-Outlet Comparison Report\n")
        f.write("=" * 70 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("SUMMARY STATISTICS:\n")
        f.write("-" * 70 + "\n")
        f.write(f"Outlets trained: {len(df)}/{len(ALL_OUTLETS)}\n")
        f.write(f"Average MAPE: {df['mape'].mean():.2f}%\n")
        f.write(f"Best MAPE: {df['mape'].min():.2f}%\n")
        f.write(f"Worst MAPE: {df['mape'].max():.2f}%\n")
        f.write(f"Average RMSE: ₹{df['rmse'].mean():,.0f}\n")
        f.write(f"Average R²: {df['r2'].mean():.3f}\n")
        f.write(f"Total training time: {df['training_time'].sum():.1f} seconds\n\n")
        
        f.write("INDIVIDUAL OUTLET PERFORMANCE:\n")
        f.write("-" * 70 + "\n")
        for _, row in df.iterrows():
            f.write(f"\n{row['outlet_code']} ({row['city']}):\n")
            f.write(f"  MAPE: {row['mape']:.2f}%\n")
            f.write(f"  RMSE: ₹{row['rmse']:,.0f}\n")
            f.write(f"  R²: {row['r2']:.3f}\n")
            f.write(f"  Training time: {row['training_time']:.1f}s\n")
        
        f.write("\n" + "=" * 70 + "\n")
        f.write("KEY FINDINGS:\n")
        f.write("-" * 70 + "\n")
        
        best = df.loc[df['mape'].idxmin()]
        f.write(f"1. Best performing outlet: {best['outlet_code']} (MAPE: {best['mape']:.2f}%)\n")
        f.write(f"2. Average accuracy across all outlets: {df['mape'].mean():.2f}%\n")
        
        if df['mape'].mean() < 15:
            f.write(f"3. ✓ TARGET ACHIEVED: Average MAPE < 15%\n")
        else:
            f.write(f"3. ⚠️  TARGET MISSED: Average MAPE > 15%\n")
        
        outlets_meeting_target = len(df[df['mape'] < 15])
        f.write(f"4. {outlets_meeting_target}/{len(df)} outlets meet individual target (<15% MAPE)\n")
        
        if forecast_data is not None:
            weekly_total = forecast_data.groupby('outlet_code')['yhat'].sum().sum()
            f.write(f"5. Total weekly forecast (all outlets): ₹{weekly_total:,.0f}\n")
    
    print(f"\n✓ Comprehensive report saved: {report_path}")
    
    print("\n" + "=" * 70)
    print("COMPARISON REPORT COMPLETE!")
    print("=" * 70)
    print("\nGenerated files:")
    print("  - outputs/plots/outlet_comparison.png")
    print("  - outputs/plots/performance_summary.png")
    print("  - outputs/plots/multi_outlet_forecast_comparison.png")
    print(f"  - {report_path}")
    print("=" * 70)


def main():
    """Main function."""
    generate_comparison_report()


if __name__ == '__main__':
    main()
