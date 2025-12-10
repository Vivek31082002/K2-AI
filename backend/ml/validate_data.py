"""
Data Validation Script
Validates that all data is ready for ML model training
"""

import pandas as pd
import numpy as np
from datetime import timedelta
import sys
import os

from backend.ml.config import *
from backend.ml.data_loader import DataLoader


class DataValidator:
    """Validate data quality and completeness"""
    
    def __init__(self):
        self.loader = DataLoader()
        self.issues = []
        self.warnings = []
        self.validations_passed = 0
        self.validations_total = 0
    
    def validate_all(self):
        """Run all validation checks"""
        print("\n" + "="*70)
        print("K2 AI - DATA VALIDATION")
        print("="*70 + "\n")
        
        self.validate_database_connection()
        self.validate_data_volume()
        self.validate_date_continuity()
        self.validate_data_quality()
        self.validate_business_logic()
        self.validate_relationships()
        
        self.print_summary()
        
        # Save validation report
        self.save_report()
        
        return len(self.issues) == 0
    
    def validate_database_connection(self):
        """Test database connectivity"""
        print("1. DATABASE CONNECTION")
        print("-" * 70)
        
        self.validations_total += 1
        
        try:
            summary = self.loader.get_data_summary()
            print(f"  ✓ Database connected successfully")
            print(f"  ✓ Found {summary['outlet_count']} active outlets")
            self.validations_passed += 1
        except Exception as e:
            self.issues.append(f"Database connection failed: {str(e)}")
            print(f"  ✗ Database connection failed: {str(e)}")
            return
        
        print()
    
    def validate_data_volume(self):
        """Validate sufficient data exists"""
        print("2. DATA VOLUME VALIDATION")
        print("-" * 70)
        
        summary = self.loader.get_data_summary()
        
        # Check orders
        self.validations_total += 1
        total_orders = summary['total_orders']
        if total_orders >= MIN_ORDERS:
            print(f"  ✓ Orders: {total_orders:,} (expected minimum: {MIN_ORDERS:,})")
            self.validations_passed += 1
        else:
            self.issues.append(f"Insufficient orders: {total_orders:,} < {MIN_ORDERS:,}")
            print(f"  ✗ Orders: {total_orders:,} (below minimum: {MIN_ORDERS:,})")
        
        # Check revenue
        self.validations_total += 1
        total_revenue = summary['total_revenue']
        if total_revenue >= MIN_REVENUE:
            print(f"  ✓ Revenue: ₹{total_revenue:,.2f} (expected minimum: ₹{MIN_REVENUE:,.2f})")
            self.validations_passed += 1
        else:
            self.warnings.append(f"Low revenue: ₹{total_revenue:,.2f}")
            print(f"  ⚠ Revenue: ₹{total_revenue:,.2f} (below expected)")
        
        # Check tables
        self.validations_total += 1
        required_tables = ['orders', 'order_items', 'daily_sales_summary', 
                          'weather_data', 'holidays_events']
        
        all_present = True
        for table in required_tables:
            if table not in summary['tables'] or summary['tables'][table] == 0:
                self.issues.append(f"Table {table} is empty or missing")
                print(f"  ✗ {table}: Missing or empty")
                all_present = False
            else:
                print(f"  ✓ {table}: {summary['tables'][table]:,} records")
        
        if all_present:
            self.validations_passed += 1
        
        print()
    
    def validate_date_continuity(self):
        """Check for gaps in daily data"""
        print("3. DATE CONTINUITY VALIDATION")
        print("-" * 70)
        
        self.validations_total += 1
        
        # Load daily sales
        df = self.loader.load_daily_sales()
        
        # Get unique dates per outlet
        outlets = df['outlet_code'].unique()
        
        all_continuous = True
        
        for outlet_code in outlets:
            outlet_df = df[df['outlet_code'] == outlet_code].sort_values('ds')
            dates = pd.to_datetime(outlet_df['ds'])
            
            # Check for gaps
            date_diffs = dates.diff()
            gaps = (date_diffs > timedelta(days=1)).sum()
            
            if gaps > 0:
                self.warnings.append(f"{outlet_code}: {gaps} date gaps found")
                print(f"  ⚠ {outlet_code}: {gaps} gaps in dates")
                all_continuous = False
            else:
                print(f"  ✓ {outlet_code}: Continuous ({len(dates)} days)")
        
        if all_continuous:
            print(f"  ✓ All outlets have continuous daily data")
            self.validations_passed += 1
        
        print()
    
    def validate_data_quality(self):
        """Check for data quality issues"""
        print("4. DATA QUALITY VALIDATION")
        print("-" * 70)
        
        df = self.loader.load_daily_sales()
        
        # Check for missing values
        self.validations_total += 1
        missing_revenue = df['y'].isna().sum()
        if missing_revenue == 0:
            print(f"  ✓ No missing revenue values")
            self.validations_passed += 1
        else:
            self.issues.append(f"Missing revenue values: {missing_revenue}")
            print(f"  ✗ Missing revenue: {missing_revenue} records")
        
        # Check for negative values
        self.validations_total += 1
        negative_revenue = (df['y'] < 0).sum()
        if negative_revenue == 0:
            print(f"  ✓ No negative revenue values")
            self.validations_passed += 1
        else:
            self.issues.append(f"Negative revenue values: {negative_revenue}")
            print(f"  ✗ Negative revenue: {negative_revenue} records")
        
        # Check for zero values
        self.validations_total += 1
        zero_revenue = (df['y'] == 0).sum()
        zero_pct = (zero_revenue / len(df)) * 100
        if zero_pct < 5:
            print(f"  ✓ Zero revenue: {zero_revenue} ({zero_pct:.1f}%)")
            self.validations_passed += 1
        else:
            self.warnings.append(f"High zero revenue: {zero_revenue} ({zero_pct:.1f}%)")
            print(f"  ⚠ Zero revenue: {zero_revenue} ({zero_pct:.1f}%)")
        
        # Statistical summary
        print(f"\n  Revenue Statistics:")
        print(f"    Mean:   ₹{df['y'].mean():,.2f}")
        print(f"    Median: ₹{df['y'].median():,.2f}")
        print(f"    Std:    ₹{df['y'].std():,.2f}")
        print(f"    Min:    ₹{df['y'].min():,.2f}")
        print(f"    Max:    ₹{df['y'].max():,.2f}")
        
        print()
    
    def validate_business_logic(self):
        """Validate QSR business logic"""
        print("5. BUSINESS LOGIC VALIDATION")
        print("-" * 70)
        
        df = self.loader.load_daily_sales()
        
        # Weekend pattern
        self.validations_total += 1
        weekday_avg = df[~df['is_weekend']]['y'].mean()
        weekend_avg = df[df['is_weekend']]['y'].mean()
        weekend_boost = ((weekend_avg / weekday_avg) - 1) * 100
        
        print(f"  Weekday avg: ₹{weekday_avg:,.2f}")
        print(f"  Weekend avg: ₹{weekend_avg:,.2f}")
        print(f"  Weekend boost: {weekend_boost:.1f}%")
        
        if 10 <= weekend_boost <= 70:
            print(f"  ✓ Weekend boost is realistic for QSR")
            self.validations_passed += 1
        else:
            self.warnings.append(f"Weekend boost unusual: {weekend_boost:.1f}%")
            print(f"  ⚠ Weekend boost seems unusual")
        
        # Holiday pattern
        if df['is_holiday'].sum() > 0:
            self.validations_total += 1
            non_holiday_avg = df[~df['is_holiday']]['y'].mean()
            holiday_avg = df[df['is_holiday']]['y'].mean()
            holiday_boost = ((holiday_avg / non_holiday_avg) - 1) * 100
            
            print(f"\n  Non-holiday avg: ₹{non_holiday_avg:,.2f}")
            print(f"  Holiday avg: ₹{holiday_avg:,.2f}")
            print(f"  Holiday boost: {holiday_boost:.1f}%")
            
            if 15 <= holiday_boost <= 100:
                print(f"  ✓ Holiday boost is realistic")
                self.validations_passed += 1
            else:
                self.warnings.append(f"Holiday boost unusual: {holiday_boost:.1f}%")
                print(f"  ⚠ Holiday boost seems unusual")
        
        print()
    
    def validate_relationships(self):
        """Validate data relationships"""
        print("6. DATA RELATIONSHIP VALIDATION")
        print("-" * 70)
        
        # Check weather data coverage
        self.validations_total += 1
        weather_df = self.loader.load_weather_data()
        sales_df = self.loader.load_daily_sales()
        
        expected_weather_records = len(sales_df)
        actual_weather_records = len(weather_df)
        
        coverage = (actual_weather_records / expected_weather_records) * 100
        
        if coverage >= 95:
            print(f"  ✓ Weather data coverage: {coverage:.1f}%")
            self.validations_passed += 1
        else:
            self.warnings.append(f"Weather data coverage: {coverage:.1f}%")
            print(f"  ⚠ Weather data coverage: {coverage:.1f}% (expected 100%)")
        
        # Check holidays
        self.validations_total += 1
        holidays_df = self.loader.load_holidays()
        
        if len(holidays_df) >= 15:
            print(f"  ✓ Holidays: {len(holidays_df)} events")
            self.validations_passed += 1
        else:
            self.warnings.append(f"Few holidays: {len(holidays_df)}")
            print(f"  ⚠ Holidays: {len(holidays_df)} events (expected 15+)")
        
        print()
    
    def print_summary(self):
        """Print validation summary"""
        print("="*70)
        print("VALIDATION SUMMARY")
        print("="*70)
        
        pass_rate = (self.validations_passed / self.validations_total) * 100
        
        print(f"\nValidations Passed: {self.validations_passed}/{self.validations_total} ({pass_rate:.1f}%)")
        print(f"Issues Found: {len(self.issues)}")
        print(f"Warnings: {len(self.warnings)}")
        
        if self.issues:
            print("\n❌ CRITICAL ISSUES:")
            for i, issue in enumerate(self.issues, 1):
                print(f"  {i}. {issue}")
        
        if self.warnings:
            print("\n⚠️  WARNINGS:")
            for i, warning in enumerate(self.warnings, 1):
                print(f"  {i}. {warning}")
        
        print("\n" + "="*70)
        
        if len(self.issues) == 0:
            print("✅ DATA VALIDATION PASSED - Ready for ML model training!")
        else:
            print("❌ DATA VALIDATION FAILED - Fix issues before training")
        
        print("="*70)
    
    def save_report(self):
        """Save validation report"""
        report_path = os.path.join(OUTPUTS_DIR, 'validation', 'data_validation_report.txt')
        
        with open(report_path, 'w') as f:
            f.write("K2 AI - Data Validation Report\n")
            f.write(f"Generated: {pd.Timestamp.now()}\n")
            f.write("="*70 + "\n\n")
            
            f.write(f"Validations Passed: {self.validations_passed}/{self.validations_total}\n")
            f.write(f"Issues: {len(self.issues)}\n")
            f.write(f"Warnings: {len(self.warnings)}\n\n")
            
            if self.issues:
                f.write("CRITICAL ISSUES:\n")
                for issue in self.issues:
                    f.write(f"  - {issue}\n")
                f.write("\n")
            
            if self.warnings:
                f.write("WARNINGS:\n")
                for warning in self.warnings:
                    f.write(f"  - {warning}\n")
        
        print(f"\n📄 Report saved: {report_path}")


if __name__ == "__main__":
    validator = DataValidator()
    success = validator.validate_all()
    validator.loader.close()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)
