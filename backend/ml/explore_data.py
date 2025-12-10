"""
Exploratory Data Analysis for K2 AI
Generates comprehensive visualizations of sales patterns
"""

import pandas as pd
import numpy as np
import sys
import os
import matplotlib.pyplot as plt

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.ml.config import *
from backend.ml.data_loader import DataLoader
from backend.ml.utils.visualization import Visualizer


class ExploratoryAnalysis:
    """Perform comprehensive EDA"""
    
    def __init__(self):
        self.loader = DataLoader()
        self.viz = Visualizer()
        
    def run_all(self):
        """Run complete EDA pipeline"""
        print("\n" + "="*70)
        print("K2 AI - EXPLORATORY DATA ANALYSIS")
        print("="*70 + "\n")
        
        # Load data
        print("Loading data...")
        sales_df = self.loader.load_daily_sales()
        weather_df = self.loader.load_weather_data()
        holidays_df = self.loader.load_holidays()
        outlets_df = self.loader.get_outlets()
        
        print(f"✓ Loaded {len(sales_df)} daily sales records")
        print(f"✓ Loaded {len(weather_df)} weather records")
        print(f"✓ Loaded {len(holidays_df)} holidays")
        print(f"✓ Loaded {len(outlets_df)} outlets")
        
        # Merge weather data
        sales_df = sales_df.merge(
            weather_df[['ds', 'outlet_id', 'temp', 'rain']],
            on=['ds', 'outlet_id'],
            how='left'
        )
        
        print("\nGenerating visualizations...\n")
        
        # 1. Overall time series
        print("1. Overall Time Series Trend")
        daily_agg = sales_df.groupby('ds')['y'].sum().reset_index()
        self.viz.plot_time_series(
            daily_agg,
            title='Daily Sales Trend (All Outlets Combined)\nJuly - December 2024',
            ylabel='Total Daily Revenue',
            save_as='01_daily_sales_trend.png'
        )
        
        # 2. Day of week pattern
        print("2. Day of Week Pattern")
        self.viz.plot_day_of_week(
            sales_df,
            title='Sales by Day of Week',
            ylabel='Average Daily Revenue',
            save_as='02_day_of_week_pattern.png'
        )
        
        # 3. Holiday impact
        print("3. Holiday Impact Analysis")
        self.viz.plot_holiday_comparison(
            sales_df,
            title='Holiday Impact on Sales',
            save_as='03_holiday_impact.png'
        )
        
        # 4. Weather correlation
        print("4. Weather vs Sales Correlation")
        # Temperature correlation
        self.viz.plot_correlation(
            sales_df,
            x_col='temp',
            y_col='y',
            x_label='Temperature (°C)',
            y_label='Daily Revenue (₹)',
            title='Temperature vs Sales',
            save_as='04_temperature_correlation.png'
        )
        
        # 5. Outlet comparison
        print("5. Outlet Performance Comparison")
        self.viz.plot_outlet_comparison(
            sales_df,
            title='Outlet Performance Comparison (6 Months)',
            save_as='05_outlet_comparison.png'
        )
        
        # 6. Monthly trend
        print("6. Monthly Revenue Trend")
        self.viz.plot_monthly_trend(
            sales_df,
            title='Monthly Sales Trend (Jul-Dec 2024)',
            save_as='06_monthly_trend.png'
        )
        
        # 7. Per-outlet time series
        print("7. Individual Outlet Trends")
        fig, axes = plt.subplots(3, 2, figsize=(18, 12))
        axes = axes.flatten()
        
        for idx, (_, outlet) in enumerate(outlets_df.iterrows()):
            if idx >= 6:
                break
                
            outlet_data = sales_df[sales_df['outlet_code'] == outlet['outlet_code']]
            
            ax = axes[idx]
            ax.plot(outlet_data['ds'], outlet_data['y'], linewidth=1.5, alpha=0.7)
            
            # Add rolling average
            rolling_avg = outlet_data['y'].rolling(window=7, center=True).mean()
            ax.plot(outlet_data['ds'], rolling_avg, linewidth=2, color='red', alpha=0.8)
            
            ax.set_title(f"{outlet['outlet_code']} - {outlet['city']}", 
                        fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.yaxis.set_major_formatter(plt.FuncFormatter(
                lambda x, p: f'₹{x/100000:.1f}L'))
        
        # Hide extra subplot if odd number of outlets
        if len(outlets_df) < 6:
            axes[len(outlets_df)].set_visible(False)
        
        plt.suptitle('Individual Outlet Performance Over Time', 
                    fontsize=16, fontweight='bold', y=0.995)
        plt.tight_layout()
        self.viz.save_plot('07_individual_outlets.png')
        
        # 8. Generate summary statistics
        print("\n8. Summary Statistics Report")
        self.generate_summary_report(sales_df, outlets_df)
        
        print("\n" + "="*70)
        print("✅ EXPLORATORY DATA ANALYSIS COMPLETE")
        print("="*70)
        print(f"\n📁 All visualizations saved to: {os.path.join(PLOTS_DIR, 'eda')}")
        
        self.loader.close()
    
    def generate_summary_report(self, sales_df, outlets_df):
        """Generate text summary report"""
        report_path = os.path.join(OUTPUTS_DIR, 'validation', 'eda_summary.txt')
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("K2 AI - Exploratory Data Analysis Summary\n")
            f.write(f"Generated: {pd.Timestamp.now()}\n")
            f.write("="*70 + "\n\n")
            
            # Overall statistics
            f.write("OVERALL STATISTICS\n")
            f.write("-"*70 + "\n")
            f.write(f"Date Range: {sales_df['ds'].min().date()} to {sales_df['ds'].max().date()}\n")
            f.write(f"Total Days: {sales_df['ds'].nunique()}\n")
            f.write(f"Total Records: {len(sales_df):,}\n")
            f.write(f"Total Revenue: ₹{sales_df['y'].sum():,.2f}\n")
            f.write(f"Average Daily Revenue: ₹{sales_df['y'].mean():,.2f}\n")
            f.write(f"Median Daily Revenue: ₹{sales_df['y'].median():,.2f}\n\n")
            
            # Weekend/Weekday comparison
            f.write("WEEKEND vs WEEKDAY\n")
            f.write("-"*70 + "\n")
            weekday_avg = sales_df[~sales_df['is_weekend']]['y'].mean()
            weekend_avg = sales_df[sales_df['is_weekend']]['y'].mean()
            boost = ((weekend_avg / weekday_avg) - 1) * 100
            f.write(f"Weekday Average: ₹{weekday_avg:,.2f}\n")
            f.write(f"Weekend Average: ₹{weekend_avg:,.2f}\n")
            f.write(f"Weekend Boost: {boost:.1f}%\n\n")
            
            # Holiday comparison
            if sales_df['is_holiday'].sum() > 0:
                f.write("HOLIDAY vs REGULAR DAYS\n")
                f.write("-"*70 + "\n")
                regular_avg = sales_df[~sales_df['is_holiday']]['y'].mean()
                holiday_avg = sales_df[sales_df['is_holiday']]['y'].mean()
                h_boost = ((holiday_avg / regular_avg) - 1) * 100
                f.write(f"Regular Days Average: ₹{regular_avg:,.2f}\n")
                f.write(f"Holiday Average: ₹{holiday_avg:,.2f}\n")
                f.write(f"Holiday Boost: {h_boost:.1f}%\n\n")
            
            # Outlet comparison
            f.write("OUTLET PERFORMANCE\n")
            f.write("-"*70 + "\n")
            outlet_stats = sales_df.groupby('outlet_code').agg({
                'y': ['mean', 'sum', 'count']
            }).reset_index()
            outlet_stats.columns = ['outlet_code', 'avg_revenue', 'total_revenue', 'days']
            outlet_stats = outlet_stats.sort_values('total_revenue', ascending=False)
            
            for _, row in outlet_stats.iterrows():
                f.write(f"\n{row['outlet_code']}:\n")
                f.write(f"  Total Revenue: ₹{row['total_revenue']:,.2f}\n")
                f.write(f"  Avg Daily: ₹{row['avg_revenue']:,.2f}\n")
                f.write(f"  Days: {int(row['days'])}\n")
            
            # Weather correlation
            if 'temp' in sales_df.columns:
                f.write("\nWEATHER CORRELATION\n")
                f.write("-"*70 + "\n")
                temp_corr = sales_df['temp'].corr(sales_df['y'])
                f.write(f"Temperature vs Sales Correlation: {temp_corr:.3f}\n")
        
        print(f"  ✓ Summary report saved: {report_path}")


if __name__ == "__main__":
    eda = ExploratoryAnalysis()
    eda.run_all()
