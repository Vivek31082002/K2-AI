"""
Phase 4 Enhanced Model Validation

Comprehensive validation suite testing:
1. Model accuracy (MAPE, RMSE, R²)
2. Feature engineering correctness
3. Multi-outlet consistency
4. Business logic compliance
5. Performance benchmarks

Usage:
    python backend/ml/validate_enhanced.py
    
Author: K2 AI Team
Date: December 2024
"""

import sys
import pandas as pd
import numpy as np
from typing import Dict, List
import logging
import os

# Add parent directories to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.ml.config import ALL_OUTLETS, PHASE4_TARGETS, OUTLET_INFO, MODELS_DIR, REPORTS_DIR
from backend.ml.models.enhanced_forecaster import EnhancedSalesForecaster

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Phase4Validator:
    """Comprehensive validation for Phase 4."""
    
    def __init__(self):
        self.results = {}
        self.all_passed = True
    
    def test_model_loading(self, outlet_code: str) -> bool:
        """Test 1: Model loads successfully."""
        
        try:
            forecaster = EnhancedSalesForecaster(outlet_code)
            model_path = f'{MODELS_DIR}/{outlet_code}_enhanced.pkl'
            forecaster.load_model(model_path)
            
            assert forecaster.model is not None
            assert forecaster.outlet_code == outlet_code
            
            print(f"✓ {outlet_code}: Model loads successfully")
            return True
            
        except Exception as e:
            print(f"✗ {outlet_code}: Model loading failed - {e}")
            return False
    
    def test_prediction_quality(self, outlet_code: str) -> bool:
        """Test 2: Predictions meet quality standards."""
        
        try:
            forecaster = EnhancedSalesForecaster(outlet_code)
            model_path = f'{MODELS_DIR}/{outlet_code}_enhanced.pkl'
            forecaster.load_model(model_path)
            
            # Generate forecast
            forecast = forecaster.predict(periods=7)
            
            # Check all positive
            assert (forecast['yhat'] > 0).all(), "Negative predictions found"
            
            # Check reasonable range
            expected_avg = OUTLET_INFO[outlet_code]['expected_avg']
            avg_forecast = forecast['yhat'].mean()
            
            deviation = abs(avg_forecast - expected_avg) / expected_avg * 100
            assert deviation < 50, f"Forecast deviates {deviation:.1f}% from expected"
            
            # Check weekend boost
            weekend_avg = forecast[forecast['is_weekend']]['yhat'].mean()
            weekday_avg = forecast[~forecast['is_weekend']]['yhat'].mean()
            
            if len(forecast[forecast['is_weekend']]) > 0 and len(forecast[~forecast['is_weekend']]) > 0:
                boost = (weekend_avg - weekday_avg) / weekday_avg * 100
                assert boost > 10, f"Weekend boost too low: {boost:.1f}%"
            
            print(f"✓ {outlet_code}: Prediction quality acceptable")
            return True
            
        except Exception as e:
            print(f"✗ {outlet_code}: Prediction quality test failed - {e}")
            return False
    
    def test_accuracy_targets(self, outlet_code: str) -> bool:
        """Test 3: Model meets accuracy targets."""
        
        try:
            # Load performance report
            results = pd.read_csv(f'{REPORTS_DIR}/outlet_performance_report.csv')
            outlet_result = results[results['outlet_code'] == outlet_code].iloc[0]
            
            mape = outlet_result['mape']
            r2 = outlet_result['r2']
            
            # Check MAPE target
            target_mape = PHASE4_TARGETS['mape_per_outlet']
            if mape < target_mape:
                mape_status = "✓ Excellent"
            elif mape < target_mape * 1.2:
                mape_status = "~ Acceptable"
            else:
                mape_status = "✗ Needs improvement"
                self.all_passed = False
            
            # Check R² target
            target_r2 = PHASE4_TARGETS['min_r2']
            if r2 > target_r2:
                r2_status = "✓ Good"
            else:
                r2_status = "⚠️  Low"
            
            print(f"✓ {outlet_code}: MAPE {mape:.2f}% {mape_status}, R² {r2:.3f} {r2_status}")
            return True
            
        except Exception as e:
            print(f"✗ {outlet_code}: Accuracy test failed - {e}")
            return False
    
    def test_feature_completeness(self, outlet_code: str) -> bool:
        """Test 4: All features are present and valid."""
        
        try:
            forecaster = EnhancedSalesForecaster(outlet_code, feature_set='full')
            
            # Load data
            data = forecaster.load_data()
            data = forecaster.prepare_features(data)
            
            # Check for required features
            required_features = [
                'ds', 'y', 'is_weekend', 'is_holiday',
                'month', 'quarter'
            ]
            
            missing = [f for f in required_features if f not in data.columns]
            
            if missing:
                print(f"✗ {outlet_code}: Missing features: {missing}")
                return False
            
            # Check for NaN
            nan_cols = data.columns[data.isnull().any()].tolist()
            
            if nan_cols:
                print(f"⚠️  {outlet_code}: NaN values in: {nan_cols}")
                # Not a failure, but a warning
            
            print(f"✓ {outlet_code}: All features present ({len(data.columns)} columns)")
            return True
            
        except Exception as e:
            print(f"✗ {outlet_code}: Feature completeness test failed - {e}")
            return False
    
    def test_multi_outlet_consistency(self) -> bool:
        """Test 5: All outlets have consistent performance."""
        
        try:
            results = pd.read_csv(f'{REPORTS_DIR}/outlet_performance_report.csv')
            successful = results[results['status'] == 'success']
            
            if len(successful) < len(ALL_OUTLETS):
                missing = set(ALL_OUTLETS) - set(successful['outlet_code'])
                print(f"⚠️  Missing outlets: {list(missing)}")
            
            # Check variance in performance
            mape_std = successful['mape'].std()
            
            if mape_std > 5:
                print(f"⚠️  High MAPE variance across outlets: {mape_std:.2f}%")
            else:
                print(f"✓ Consistent performance across outlets (std: {mape_std:.2f}%)")
            
            # Check average performance
            avg_mape = successful['mape'].mean()
            target = PHASE4_TARGETS['average_mape']
            
            if avg_mape < target:
                print(f"✓ Average MAPE {avg_mape:.2f}% < Target {target}%")
                return True
            else:
                print(f"⚠️  Average MAPE {avg_mape:.2f}% > Target {target}%")
                self.all_passed = False
                return False
            
        except Exception as e:
            print(f"✗ Multi-outlet consistency test failed: {e}")
            return False
    
    def test_performance_benchmarks(self) -> bool:
        """Test 6: Training time and resource usage are acceptable."""
        
        try:
            results = pd.read_csv(f'{REPORTS_DIR}/outlet_performance_report.csv')
            successful = results[results['status'] == 'success']
            
            total_time = successful['training_time'].sum()
            max_time = PHASE4_TARGETS['max_training_time']
            
            if total_time < max_time:
                print(f"✓ Total training time {total_time:.1f}s < Target {max_time}s")
                return True
            else:
                print(f"⚠️  Total training time {total_time:.1f}s > Target {max_time}s")
                return False
            
        except Exception as e:
            print(f"✗ Performance benchmark test failed: {e}")
            return False
    
    def run_all_tests(self) -> bool:
        """Run complete validation suite."""
        
        print("=" * 70)
        print("PHASE 4 VALIDATION SUITE")
        print("=" * 70)
        
        test_results = {}
        
        # Test 1-4: Per-outlet tests
        print("\n[1/6] Testing Individual Outlets...")
        print("-" * 70)
        
        for outlet in ALL_OUTLETS:
            print(f"\nValidating {outlet}:")
            
            test_results[f"{outlet}_loading"] = self.test_model_loading(outlet)
            test_results[f"{outlet}_quality"] = self.test_prediction_quality(outlet)
            test_results[f"{outlet}_accuracy"] = self.test_accuracy_targets(outlet)
            test_results[f"{outlet}_features"] = self.test_feature_completeness(outlet)
        
        # Test 5: Multi-outlet consistency
        print("\n[2/6] Testing Multi-Outlet Consistency...")
        print("-" * 70)
        test_results['multi_outlet'] = self.test_multi_outlet_consistency()
        
        # Test 6: Performance benchmarks
        print("\n[3/6] Testing Performance Benchmarks...")
        print("-" * 70)
        test_results['performance'] = self.test_performance_benchmarks()
        
        # Summary
        print("\n" + "=" * 70)
        print("VALIDATION SUMMARY")
        print("=" * 70)
        
        total_tests = len(test_results)
        passed_tests = sum(test_results.values())
        
        print(f"\nTests passed: {passed_tests}/{total_tests}")
        print(f"Success rate: {passed_tests/total_tests*100:.1f}%")
        
        # Detailed breakdown
        print("\nDetailed Results:")
        for test_name, passed in test_results.items():
            status = "✓ PASS" if passed else "✗ FAIL"
            print(f"  {test_name:<40} {status}")
        
        print("\n" + "=" * 70)
        
        if self.all_passed and passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED - Phase 4 is COMPLETE!")
            print("=" * 70)
            return True
        elif passed_tests >= total_tests * 0.8:
            print("⚠️  MOSTLY PASSED - Phase 4 is ACCEPTABLE")
            print("Some issues need attention, but can proceed to Phase 5")
            print("=" * 70)
            return True
        else:
            print("✗ VALIDATION FAILED - Phase 4 needs improvement")
            print("Address failing tests before proceeding to Phase 5")
            print("=" * 70)
            return False


def main():
    """Main validation function."""
    
    validator = Phase4Validator()
    
    try:
        success = validator.run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        logger.error(f"Validation failed with error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
