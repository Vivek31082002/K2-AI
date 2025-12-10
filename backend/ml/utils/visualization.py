"""
Visualization utilities for K2 AI
Reusable plotting functions with consistent styling
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict
import os
import sys
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.ml.config import PLOTS_DIR

logger = logging.getLogger(__name__)

# Set consistent style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (15, 6)
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.titleweight'] = 'bold'


class Visualizer:
    """Create consistent, production-ready visualizations"""
    
    @staticmethod
    def save_plot(filename, subfolder='eda'):
        """Save plot to outputs folder"""
        output_dir = os.path.join(PLOTS_DIR, subfolder)
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Saved: {filename}")
        return filepath
    
    @staticmethod
    def plot_time_series(df, date_col='ds', value_col='y', title='Time Series', 
                         ylabel='Value', save_as=None):
        """
        Plot time series with trend
        
        Args:
            df: DataFrame with date and value columns
            date_col: Name of date column
            value_col: Name of value column
            title: Plot title
            ylabel: Y-axis label
            save_as: Filename to save (None = display only)
        """
        fig, ax = plt.subplots(figsize=(16, 6))
        
        # Plot line
        ax.plot(df[date_col], df[value_col], linewidth=1.5, alpha=0.7, color='steelblue')
        
        # Add rolling average
        if len(df) > 7:
            rolling_avg = df[value_col].rolling(window=7, center=True).mean()
            ax.plot(df[date_col], rolling_avg, linewidth=2.5, alpha=0.9, 
                   color='darkred', label='7-day Moving Average')
        
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Format y-axis for currency
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'₹{x/100000:.1f}L'))
        
        plt.tight_layout()
        
        if save_as:
            return Visualizer.save_plot(save_as)
        else:
            plt.show()
    
    @staticmethod
    def plot_day_of_week(df, value_col='y', title='Day of Week Pattern', 
                         ylabel='Average Revenue', save_as=None):
        """
        Plot average values by day of week
        
        Args:
            df: DataFrame with 'day_of_week' and value column
            value_col: Name of value column
            title: Plot title
            ylabel: Y-axis label
            save_as: Filename to save
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Calculate averages by day
        # Database uses 0=Sunday, 1=Monday, ..., 6=Saturday
        day_avg = df.groupby('day_of_week')[value_col].mean().reset_index()
        day_avg = day_avg.sort_values('day_of_week')
        
        # Map: 0=Sun, 1=Mon, 2=Tue, 3=Wed, 4=Thu, 5=Fri, 6=Sat
        day_mapping = {0: 'Sun', 1: 'Mon', 2: 'Tue', 3: 'Wed', 4: 'Thu', 5: 'Fri', 6: 'Sat'}
        day_avg['day_name'] = day_avg['day_of_week'].map(day_mapping)
        
        # Reorder to show Monday first (more intuitive)
        day_order = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        day_avg['day_order'] = day_avg['day_name'].map({day: i for i, day in enumerate(day_order)})
        day_avg = day_avg.sort_values('day_order')
        
        # Color bars: weekdays=blue, weekends=red (Sat=6, Sun=0)
        colors = ['#e74c3c' if dow in [0, 6] else '#3498db' for dow in day_avg['day_of_week']]
        bars = ax.bar(day_avg['day_name'], day_avg[value_col], color=colors, alpha=0.7)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'₹{height/100000:.1f}L',
                   ha='center', va='bottom', fontweight='bold')
        
        # Calculate weekend boost using is_weekend flag from data
        weekday_avg = df[~df['is_weekend']][value_col].mean()
        weekend_avg = df[df['is_weekend']][value_col].mean()
        boost = ((weekend_avg / weekday_avg) - 1) * 100
        
        ax.set_title(f'{title}\nWeekend Boost: {boost:.1f}%', 
                    fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Day of Week', fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add legend
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#3498db', alpha=0.7, label='Weekday'),
            Patch(facecolor='#e74c3c', alpha=0.7, label='Weekend')
        ]
        ax.legend(handles=legend_elements, loc='upper right')
        
        plt.tight_layout()
        
        if save_as:
            return Visualizer.save_plot(save_as)
        else:
            plt.show()
    
    @staticmethod
    def plot_holiday_comparison(df, value_col='y', title='Holiday Impact', 
                               save_as=None):
        """
        Compare holiday vs non-holiday performance
        
        Args:
            df: DataFrame with 'is_holiday' and value column
            value_col: Name of value column
            title: Plot title
            save_as: Filename to save
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Calculate averages
        non_holiday_avg = df[~df['is_holiday']][value_col].mean()
        holiday_avg = df[df['is_holiday']][value_col].mean()
        boost = ((holiday_avg / non_holiday_avg) - 1) * 100
        
        # Bar chart
        categories = ['Regular Days', 'Holidays']
        values = [non_holiday_avg, holiday_avg]
        colors = ['#3498db', '#e74c3c']
        
        bars = ax1.bar(categories, values, color=colors, alpha=0.7, width=0.5)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'₹{height/100000:.1f}L',
                    ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        ax1.set_title(f'Average Daily Revenue\nHoliday Boost: {boost:.1f}%', 
                     fontsize=14, fontweight='bold')
        ax1.set_ylabel('Average Revenue', fontsize=12)
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Distribution plot
        non_holiday_data = df[~df['is_holiday']][value_col]
        holiday_data = df[df['is_holiday']][value_col]
        
        ax2.hist(non_holiday_data, bins=30, alpha=0.6, color='#3498db', 
                label=f'Regular Days (n={len(non_holiday_data)})')
        ax2.hist(holiday_data, bins=15, alpha=0.6, color='#e74c3c', 
                label=f'Holidays (n={len(holiday_data)})')
        
        ax2.axvline(non_holiday_avg, color='#3498db', linestyle='--', 
                   linewidth=2, label='Regular Avg')
        ax2.axvline(holiday_avg, color='#e74c3c', linestyle='--', 
                   linewidth=2, label='Holiday Avg')
        
        ax2.set_title('Revenue Distribution', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Daily Revenue', fontsize=12)
        ax2.set_ylabel('Frequency', fontsize=12)
        ax2.legend()
        ax2.grid(True, alpha=0.3, axis='y')
        
        plt.suptitle(title, fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        if save_as:
            return Visualizer.save_plot(save_as)
        else:
            plt.show()
    
    @staticmethod
    def plot_correlation(df, x_col, y_col, x_label, y_label, title, save_as=None):
        """
        Plot scatter plot with correlation
        
        Args:
            df: DataFrame
            x_col: X-axis column name
            y_col: Y-axis column name
            x_label: X-axis label
            y_label: Y-axis label
            title: Plot title
            save_as: Filename to save
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Remove NaN values
        plot_df = df[[x_col, y_col]].dropna()
        
        # Scatter plot
        ax.scatter(plot_df[x_col], plot_df[y_col], alpha=0.5, s=50, color='steelblue')
        
        # Add trend line
        z = np.polyfit(plot_df[x_col], plot_df[y_col], 1)
        p = np.poly1d(z)
        ax.plot(plot_df[x_col], p(plot_df[x_col]), "r--", linewidth=2, alpha=0.8, 
               label='Trend Line')
        
        # Calculate correlation
        corr = plot_df[x_col].corr(plot_df[y_col])
        
        ax.set_title(f'{title}\nCorrelation: {corr:.3f}', 
                    fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel(x_label, fontsize=12)
        ax.set_ylabel(y_label, fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.tight_layout()
        
        if save_as:
            return Visualizer.save_plot(save_as)
        else:
            plt.show()
    
    @staticmethod
    def plot_outlet_comparison(df, outlet_col='outlet_code', value_col='y', 
                              title='Outlet Performance', save_as=None):
        """
        Compare performance across outlets
        
        Args:
            df: DataFrame with outlet and value columns
            outlet_col: Outlet identifier column
            value_col: Value column to compare
            title: Plot title
            save_as: Filename to save
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Calculate metrics per outlet
        outlet_stats = df.groupby(outlet_col).agg({
            value_col: ['mean', 'sum', 'count']
        }).reset_index()
        outlet_stats.columns = [outlet_col, 'avg_revenue', 'total_revenue', 'days']
        outlet_stats = outlet_stats.sort_values('total_revenue', ascending=False)
        
        # Bar chart - Total Revenue
        colors = plt.cm.viridis(np.linspace(0, 1, len(outlet_stats)))
        bars1 = ax1.bar(outlet_stats[outlet_col], outlet_stats['total_revenue'], 
                       color=colors, alpha=0.7)
        
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'₹{height/10000000:.1f}Cr',
                    ha='center', va='bottom', fontweight='bold')
        
        ax1.set_title('Total Revenue (6 Months)', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Outlet', fontsize=12)
        ax1.set_ylabel('Total Revenue', fontsize=12)
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Bar chart - Average Daily Revenue
        bars2 = ax2.bar(outlet_stats[outlet_col], outlet_stats['avg_revenue'], 
                       color=colors, alpha=0.7)
        
        for bar in bars2:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'₹{height/100000:.1f}L',
                    ha='center', va='bottom', fontweight='bold')
        
        ax2.set_title('Average Daily Revenue', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Outlet', fontsize=12)
        ax2.set_ylabel('Average Daily Revenue', fontsize=12)
        ax2.grid(True, alpha=0.3, axis='y')
        
        plt.suptitle(title, fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        if save_as:
            return Visualizer.save_plot(save_as)
        else:
            plt.show()
    
    @staticmethod
    def plot_monthly_trend(df, date_col='ds', value_col='y', 
                          title='Monthly Trend', save_as=None):
        """
        Plot monthly aggregated trend
        
        Args:
            df: DataFrame with date and value columns
            date_col: Date column name
            value_col: Value column name
            title: Plot title
            save_as: Filename to save
        """
        fig, ax = plt.subplots(figsize=(14, 6))
        
        # Aggregate by month
        df_monthly = df.copy()
        df_monthly['month'] = pd.to_datetime(df_monthly[date_col]).dt.to_period('M')
        monthly_stats = df_monthly.groupby('month').agg({
            value_col: ['sum', 'mean', 'count']
        }).reset_index()
        monthly_stats.columns = ['month', 'total', 'average', 'days']
        monthly_stats['month_str'] = monthly_stats['month'].astype(str)
        
        # Create bar plot
        x = range(len(monthly_stats))
        width = 0.35
        
        bars1 = ax.bar([i - width/2 for i in x], monthly_stats['total']/10000000, 
                       width, label='Total Revenue (Cr)', alpha=0.7, color='steelblue')
        
        ax2 = ax.twinx()
        bars2 = ax2.bar([i + width/2 for i in x], monthly_stats['average']/100000, 
                       width, label='Avg Daily (L)', alpha=0.7, color='coral')
        
        # Add value labels
        for i, bar in enumerate(bars1):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'₹{height:.1f}Cr',
                   ha='center', va='bottom', fontsize=9)
        
        for i, bar in enumerate(bars2):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'₹{height:.1f}L',
                    ha='center', va='bottom', fontsize=9)
        
        ax.set_xlabel('Month', fontsize=12)
        ax.set_ylabel('Total Revenue (Crores)', fontsize=12, color='steelblue')
        ax2.set_ylabel('Average Daily Revenue (Lakhs)', fontsize=12, color='coral')
        ax.set_xticks(x)
        ax.set_xticklabels(monthly_stats['month_str'])
        ax.tick_params(axis='y', labelcolor='steelblue')
        ax2.tick_params(axis='y', labelcolor='coral')
        
        # Combine legends
        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        if save_as:
            return Visualizer.save_plot(save_as)
        else:
            plt.show()


# Keep existing functions for backward compatibility
def plot_forecast(actual, forecast, dates, title="Forecast vs Actual", save_path=None):
    """Plot forecast vs actual values"""
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(dates, actual, label='Actual', linewidth=2, alpha=0.7)
    ax.plot(dates, forecast, label='Forecast', linewidth=2, alpha=0.7)
    ax.set_xlabel('Date')
    ax.set_ylabel('Revenue (₹)')
    ax.set_title(title)
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✓ Plot saved: {save_path}")
    return fig, ax


def plot_forecast_with_confidence(actual, forecast, lower, upper, dates, 
                                   title="Forecast with Confidence Interval", save_path=None):
    """Plot forecast with confidence intervals"""
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.fill_between(dates, lower, upper, alpha=0.2, label='95% Confidence Interval')
    ax.plot(dates, actual, label='Actual', linewidth=2, alpha=0.7)
    ax.plot(dates, forecast, label='Forecast', linewidth=2, alpha=0.7)
    ax.set_xlabel('Date')
    ax.set_ylabel('Revenue (₹)')
    ax.set_title(title)
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✓ Plot saved: {save_path}")
    return fig, ax


def plot_residuals(actual, forecast, title="Residuals Plot", save_path=None):
    """Plot residuals (errors) for forecast"""
    residuals = actual - forecast
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].plot(residuals, alpha=0.7)
    axes[0].axhline(y=0, color='r', linestyle='--', linewidth=2)
    axes[0].set_xlabel('Index')
    axes[0].set_ylabel('Residual')
    axes[0].set_title('Residuals Over Time')
    axes[0].grid(True, alpha=0.3)
    axes[1].hist(residuals, bins=30, alpha=0.7, edgecolor='black')
    axes[1].axvline(x=0, color='r', linestyle='--', linewidth=2)
    axes[1].set_xlabel('Residual')
    axes[1].set_ylabel('Frequency')
    axes[1].set_title('Residuals Distribution')
    axes[1].grid(True, alpha=0.3)
    plt.suptitle(title, fontsize=14)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✓ Plot saved: {save_path}")
    return fig, axes


def plot_feature_importance(features, importance, title="Feature Importance", save_path=None):
    """Plot feature importance"""
    sorted_idx = np.argsort(importance)[::-1]
    features_sorted = [features[i] for i in sorted_idx]
    importance_sorted = importance[sorted_idx]
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(features_sorted, importance_sorted)
    ax.set_xlabel('Importance')
    ax.set_title(title)
    ax.grid(True, alpha=0.3, axis='x')
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✓ Plot saved: {save_path}")
    return fig, ax


def plot_forecast_comparison(historical_data, forecast, title="Forecast Comparison", save_path=None):
    """
    Plot historical data with forecast overlay
    
    Args:
        historical_data: DataFrame with 'ds' and 'y' columns
        forecast: DataFrame with 'ds', 'yhat', 'yhat_lower', 'yhat_upper' columns
        title: Plot title
        save_path: Path to save plot
    """
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # Plot historical data
    ax.plot(historical_data['ds'], historical_data['y'], 'ko', 
           markersize=3, alpha=0.5, label='Historical Data')
    
    # Plot forecast
    ax.plot(forecast['ds'], forecast['yhat'], 'b-', 
           linewidth=2, label='Forecast')
    
    # Plot confidence intervals
    ax.fill_between(forecast['ds'], forecast['yhat_lower'], forecast['yhat_upper'],
                   alpha=0.3, color='blue', label='80% Confidence Interval')
    
    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Revenue (₹)', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    # Format y-axis as currency
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'₹{x/1000:.0f}K'))
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✓ Plot saved: {save_path}")
    else:
        plt.show()
    
    plt.close()
    return fig, ax


def plot_outlet_comparison(results_df: pd.DataFrame, save_path: str = None):
    """
    Create multi-outlet performance comparison chart.
    
    Args:
        results_df: DataFrame with columns: outlet_code, mape, rmse, r2
        save_path: Where to save plot
    """
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    
    # Filter successful outlets
    df = results_df[results_df['status'] == 'success'].copy()
    df = df.sort_values('mape')
    
    # Plot 1: MAPE comparison
    axes[0].barh(df['outlet_code'], df['mape'], color='steelblue')
    axes[0].axvline(15, color='red', linestyle='--', label='Target (15%)')
    axes[0].set_xlabel('MAPE (%)')
    axes[0].set_title('Prediction Accuracy by Outlet')
    axes[0].legend()
    axes[0].grid(axis='x', alpha=0.3)
    
    # Plot 2: RMSE comparison
    axes[1].barh(df['outlet_code'], df['rmse']/1000, color='coral')
    axes[1].set_xlabel('RMSE (₹ thousands)')
    axes[1].set_title('Prediction Error by Outlet')
    axes[1].grid(axis='x', alpha=0.3)
    
    # Plot 3: R² comparison
    axes[2].barh(df['outlet_code'], df['r2'], color='seagreen')
    axes[2].axvline(0.70, color='red', linestyle='--', label='Target (0.70)')
    axes[2].set_xlabel('R² Score')
    axes[2].set_title('Model Fit by Outlet')
    axes[2].legend()
    axes[2].grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"✓ Outlet comparison plot saved: {save_path}")
    
    plt.close()


def plot_feature_importance_chart(feature_importance: Dict, save_path: str = None):
    """
    Create feature importance bar chart.
    
    Args:
        feature_importance: Dict mapping feature names to importance scores
        save_path: Where to save plot
    """
    # Sort by importance
    sorted_features = sorted(
        feature_importance.items(),
        key=lambda x: x[1],
        reverse=True
    )
    
    features = [f[0] for f in sorted_features]
    importances = [f[1] for f in sorted_features]
    
    # Create plot
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['darkgreen' if imp > 15 else 'steelblue' if imp > 5 else 'lightgray' 
              for imp in importances]
    
    ax.barh(features, importances, color=colors)
    ax.set_xlabel('Importance (%)')
    ax.set_title('Feature Importance Analysis')
    ax.axvline(15, color='red', linestyle='--', alpha=0.5, label='Significant (>15%)')
    ax.axvline(5, color='orange', linestyle='--', alpha=0.5, label='Minor (<5%)')
    ax.legend()
    ax.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"✓ Feature importance plot saved: {save_path}")
    
    plt.close()


def plot_actual_vs_predicted(actual: np.ndarray, predicted: np.ndarray,
                            dates: pd.Series = None, save_path: str = None):
    """
    Create actual vs predicted overlay plot.
    
    Args:
        actual: Actual values
        predicted: Predicted values
        dates: Date series for x-axis
        save_path: Where to save plot
    """
    fig, axes = plt.subplots(2, 1, figsize=(14, 8))
    
    x = dates if dates is not None else range(len(actual))
    
    # Plot 1: Time series overlay
    axes[0].plot(x, actual, 'o-', label='Actual', color='black', alpha=0.6)
    axes[0].plot(x, predicted, 's-', label='Predicted', color='red', alpha=0.6)
    axes[0].set_ylabel('Revenue (₹)')
    axes[0].set_title('Actual vs Predicted Revenue')
    axes[0].legend()
    axes[0].grid(alpha=0.3)
    
    if dates is not None:
        axes[0].tick_params(axis='x', rotation=45)
    
    # Plot 2: Scatter plot with perfect prediction line
    axes[1].scatter(actual, predicted, alpha=0.5, color='steelblue')
    
    # Perfect prediction line
    min_val = min(actual.min(), predicted.min())
    max_val = max(actual.max(), predicted.max())
    axes[1].plot([min_val, max_val], [min_val, max_val], 'r--', 
                label='Perfect Prediction', linewidth=2)
    
    axes[1].set_xlabel('Actual Revenue (₹)')
    axes[1].set_ylabel('Predicted Revenue (₹)')
    axes[1].set_title('Prediction Accuracy Scatter')
    axes[1].legend()
    axes[1].grid(alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"✓ Actual vs predicted plot saved: {save_path}")
    
    plt.close()


def plot_performance_summary(results_df: pd.DataFrame, save_path: str = None):
    """
    Create comprehensive performance summary dashboard.
    
    Args:
        results_df: DataFrame with outlet performance metrics
        save_path: Where to save plot
    """
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
    
    df = results_df[results_df['status'] == 'success'].copy()
    
    # Plot 1: MAPE distribution (top left)
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.hist(df['mape'], bins=10, color='steelblue', edgecolor='black')
    ax1.axvline(df['mape'].mean(), color='red', linestyle='--', label=f"Mean: {df['mape'].mean():.1f}%")
    ax1.set_xlabel('MAPE (%)')
    ax1.set_ylabel('Count')
    ax1.set_title('MAPE Distribution')
    ax1.legend()
    
    # Plot 2: R² distribution (top middle)
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.hist(df['r2'], bins=10, color='seagreen', edgecolor='black')
    ax2.axvline(df['r2'].mean(), color='red', linestyle='--', label=f"Mean: {df['r2'].mean():.2f}")
    ax2.set_xlabel('R² Score')
    ax2.set_ylabel('Count')
    ax2.set_title('R² Distribution')
    ax2.legend()
    
    # Plot 3: Training time (top right)
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.bar(df['outlet_code'], df['training_time'], color='coral')
    ax3.set_xlabel('Outlet')
    ax3.set_ylabel('Time (seconds)')
    ax3.set_title('Training Time by Outlet')
    ax3.tick_params(axis='x', rotation=45)
    
    # Plot 4: MAPE by outlet (middle, spanning 2 columns)
    ax4 = fig.add_subplot(gs[1, :2])
    df_sorted = df.sort_values('mape')
    colors = ['green' if mape < 15 else 'orange' for mape in df_sorted['mape']]
    ax4.barh(df_sorted['outlet_code'], df_sorted['mape'], color=colors)
    ax4.axvline(15, color='red', linestyle='--', label='Target (15%)')
    ax4.set_xlabel('MAPE (%)')
    ax4.set_title('Prediction Accuracy Ranking')
    ax4.legend()
    
    # Plot 5: City comparison (middle right)
    ax5 = fig.add_subplot(gs[1, 2])
    city_avg = df.groupby('city')['mape'].mean().sort_values()
    ax5.barh(city_avg.index, city_avg.values, color='steelblue')
    ax5.set_xlabel('Average MAPE (%)')
    ax5.set_title('Performance by City')
    
    # Plot 6: Stats table (bottom, full width)
    ax6 = fig.add_subplot(gs[2, :])
    ax6.axis('tight')
    ax6.axis('off')
    
    stats_data = [
        ['Metric', 'Mean', 'Best', 'Worst', 'Std Dev'],
        ['MAPE (%)', f"{df['mape'].mean():.2f}", f"{df['mape'].min():.2f}", 
         f"{df['mape'].max():.2f}", f"{df['mape'].std():.2f}"],
        ['RMSE (₹)', f"{df['rmse'].mean():,.0f}", f"{df['rmse'].min():,.0f}", 
         f"{df['rmse'].max():,.0f}", f"{df['rmse'].std():,.0f}"],
        ['R² Score', f"{df['r2'].mean():.3f}", f"{df['r2'].max():.3f}", 
         f"{df['r2'].min():.3f}", f"{df['r2'].std():.3f}"],
        ['Time (s)', f"{df['training_time'].mean():.1f}", f"{df['training_time'].min():.1f}", 
         f"{df['training_time'].max():.1f}", f"{df['training_time'].std():.1f}"]
    ]
    
    table = ax6.table(cellText=stats_data, cellLoc='center', loc='center',
                     colWidths=[0.2, 0.2, 0.2, 0.2, 0.2])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)
    
    # Style header row
    for i in range(5):
        table[(0, i)].set_facecolor('#4CAF50')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    plt.suptitle('Phase 4 - Multi-Outlet Performance Summary', 
                fontsize=16, fontweight='bold', y=0.98)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"✓ Performance summary saved: {save_path}")
    
    plt.close()


print("✓ Visualization utilities loaded")
