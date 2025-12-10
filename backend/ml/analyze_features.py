"""
Feature Analysis Script

Analyzes:
1. Which features contribute most to predictions
2. Weather impact on sales
3. Holiday vs weekend effect
4. Lag feature effectiveness

Usage:
    python backend/ml/analyze_features.py --outlet PP001
    
Author: K2 AI Team
Date: December 2024
"""

import argparse
import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime
import logging

# Add parent directories to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.ml.models.enhanced_forecaster import EnhancedSalesForecaster
from backend.ml.utils.visualization import plot_feature_importance_chart
from backend.ml.config import OUTLET_INFO, PLOTS_DIR, REPORTS_DIR, MODELS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def analyze_features_for_outlet(outlet_code: str):
    """
    Comprehensive feature analysis for a single outlet.
    
    Args:
        outlet_code: Outlet ID
        
    Returns:
        dict: Analysis results
    """
    
    print("=" * 70)
    print(f"Feature Analysis: {outlet_code} ({OUTLET_INFO[outlet_code]['city']})")
    print("=" * 70)
    
    # Load trained model
    print("\n[1/5] Loading trained model...")
    model_path = f'{MODELS_DIR}/{outlet_code}_enhanced.pkl'
    
    try:
        forecaster = EnhancedSalesForecaster(outlet_code)
        forecaster.load_model(model_path)
        print(f"✓ Model loaded successfully")
    except FileNotFoundError:
        print(f"✗ Model not found. Please train first:")
        print(f"  python backend/ml/train_enhanced.py --outlet {outlet_code}")
        return None
    
    # Get feature importance
    print("\n[2/5] Analyzing feature importance...")
    feature_importance = forecaster.feature_importance
    
    if not feature_importance:
        print("⚠️  Feature importance not available in saved model")
        print("  Recalculating...")
        feature_importance = forecaster.analyze_feature_importance()
    
    # Sort by importance
    sorted_features = sorted(
        feature_importance.items(),
        key=lambda x: x[1],
        reverse=True
    )
    
    print("\nFeature Importance Rankings:")
    print("-" * 70)
    print(f"{'Rank':<6} {'Feature':<25} {'Importance':>15} {'Category':<15}")
    print("-" * 70)
    
    for rank, (feature, importance) in enumerate(sorted_features, 1):
        # Categorize feature
        if 'weekend' in feature or 'holiday' in feature:
            category = "Temporal"
        elif 'temperature' in feature or 'rain' in feature or 'condition' in feature:
            category = "Weather"
        elif 'lag' in feature or 'rolling' in feature:
            category = "Historical"
        elif 'payday' in feature or 'month' in feature:
            category = "Seasonal"
        else:
            category = "Other"
        
        impact_str = "🔴 Major" if importance > 15 else "🟡 Moderate" if importance > 5 else "🟢 Minor"
        
        print(f"{rank:<6} {feature:<25} {importance:>12.1f}%   {category:<15} {impact_str}")
    
    print("-" * 70)
    
    # Aggregate by category
    print("\n[3/5] Aggregate Impact by Category:")
    
    category_impact = {
        'Temporal': 0,
        'Weather': 0,
        'Historical': 0,
        'Seasonal': 0,
        'Other': 0
    }
    
    for feature, importance in feature_importance.items():
        if 'weekend' in feature or 'holiday' in feature:
            category_impact['Temporal'] += importance
        elif 'temperature' in feature or 'rain' in feature or 'condition' in feature:
            category_impact['Weather'] += importance
        elif 'lag' in feature or 'rolling' in feature:
            category_impact['Historical'] += importance
        elif 'payday' in feature or 'month' in feature:
            category_impact['Seasonal'] += importance
        else:
            category_impact['Other'] += importance
    
    print("-" * 50)
    for category, impact in sorted(category_impact.items(), key=lambda x: x[1], reverse=True):
        if impact > 0:
            print(f"{category:<20} {impact:>8.1f}%")
    print("-" * 50)
    
    # Weather analysis
    print("\n[4/5] Weather Impact Analysis:")
    
    weather_features = {k: v for k, v in feature_importance.items() 
                       if 'temperature' in k or 'rain' in k or 'condition' in k}
    
    if weather_features:
        total_weather_impact = sum(weather_features.values())
        print(f"\nTotal Weather Impact: {total_weather_impact:.1f}%")
        
        for feature, impact in sorted(weather_features.items(), key=lambda x: x[1], reverse=True):
            print(f"  {feature:<20} {impact:>6.1f}%")
        
        if total_weather_impact > 15:
            print("\n✓ Weather features are SIGNIFICANT predictors")
        elif total_weather_impact > 5:
            print("\n→ Weather features have MODERATE impact")
        else:
            print("\n→ Weather features have MINOR impact")
    else:
        print("  No weather features in model")
    
    # Temporal patterns
    print("\n[5/5] Temporal Pattern Analysis:")
    
    temporal_features = {k: v for k, v in feature_importance.items() 
                        if 'weekend' in k or 'holiday' in k}
    
    if temporal_features:
        for feature, impact in sorted(temporal_features.items(), key=lambda x: x[1], reverse=True):
            print(f"  {feature:<20} {impact:>6.1f}%")
        
        weekend_impact = temporal_features.get('is_weekend', 0)
        holiday_impact = temporal_features.get('is_holiday', 0)
        
        if weekend_impact > holiday_impact:
            print(f"\n→ Weekends have STRONGER impact than holidays (+{weekend_impact-holiday_impact:.1f}%)")
        elif holiday_impact > weekend_impact:
            print(f"\n→ Holidays have STRONGER impact than weekends (+{holiday_impact-weekend_impact:.1f}%)")
        else:
            print("\n→ Weekends and holidays have SIMILAR impact")
    
    # Create visualization
    print("\n[6/5] Creating visualization...")
    plot_path = f'{PLOTS_DIR}/feature_importance_{outlet_code}.png'
    plot_feature_importance_chart(feature_importance, save_path=plot_path)
    print(f"✓ Visualization saved: {plot_path}")
    
    # Save report
    print("\n[7/5] Saving detailed report...")
    report_path = f'{REPORTS_DIR}/feature_analysis_{outlet_code}.txt'
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"Feature Analysis Report\n")
        f.write(f"Outlet: {outlet_code} ({OUTLET_INFO[outlet_code]['city']})\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"=" * 70 + "\n\n")
        
        f.write("FEATURE IMPORTANCE RANKINGS:\n")
        f.write("-" * 70 + "\n")
        for rank, (feature, importance) in enumerate(sorted_features, 1):
            f.write(f"{rank}. {feature:<30} {importance:>8.1f}%\n")
        
        f.write("\n" + "=" * 70 + "\n")
        f.write("CATEGORY IMPACT SUMMARY:\n")
        f.write("-" * 70 + "\n")
        for category, impact in sorted(category_impact.items(), key=lambda x: x[1], reverse=True):
            if impact > 0:
                f.write(f"{category:<20} {impact:>8.1f}%\n")
        
        f.write("\n" + "=" * 70 + "\n")
        f.write("KEY INSIGHTS:\n")
        f.write("-" * 70 + "\n")
        
        top_3 = sorted_features[:3]
        f.write(f"1. Top 3 Features: {', '.join([f[0] for f in top_3])}\n")
        f.write(f"2. Combined impact of top 3: {sum([f[1] for f in top_3]):.1f}%\n")
        
        if category_impact['Weather'] > 15:
            f.write(f"3. Weather is a MAJOR factor ({category_impact['Weather']:.1f}%)\n")
        
        if category_impact['Temporal'] > category_impact['Historical']:
            f.write(f"4. Temporal patterns dominate over historical patterns\n")
        
    print(f"✓ Report saved: {report_path}")
    
    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE!")
    print("=" * 70)
    
    return {
        'feature_importance': feature_importance,
        'category_impact': category_impact,
        'top_features': sorted_features[:5]
    }


def main():
    """Main function with CLI."""
    
    parser = argparse.ArgumentParser(description='Analyze Feature Importance')
    parser.add_argument('--outlet', type=str, required=True, help='Outlet code')
    
    args = parser.parse_args()
    
    results = analyze_features_for_outlet(args.outlet)
    
    if results:
        print("\n✓ Analysis complete!")
    else:
        print("\n✗ Analysis failed!")


if __name__ == '__main__':
    main()
