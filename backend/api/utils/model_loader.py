"""
Model Loading Utility
"""

import sys
import os
from pathlib import Path
from typing import Dict

# Add parent directories to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_dir))))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'backend', 'ml'))

from backend.ml.models.enhanced_forecaster import EnhancedSalesForecaster


class ModelCache:
    """Cache for loaded ML models."""
    
    def __init__(self, models_path: str):
        # Resolve path relative to project root
        if not os.path.isabs(models_path):
            # Find project root by looking for the models directory
            # Start from current file and go up until we find it
            current_file = os.path.abspath(__file__)
            # backend/api/utils/model_loader.py
            current_dir = os.path.dirname(current_file)
            
            # Try going up from the current file location
            project_root = None
            search_dir = current_dir
            for _ in range(6):  # Max 6 levels up
                test_path = os.path.join(search_dir, models_path)
                if os.path.exists(test_path):
                    project_root = search_dir
                    break
                parent = os.path.dirname(search_dir)
                if parent == search_dir:  # Reached filesystem root
                    break
                search_dir = parent
            
            # If not found, try from current working directory
            if project_root is None:
                cwd = os.getcwd()
                test_path = os.path.join(cwd, models_path)
                if os.path.exists(test_path):
                    project_root = cwd
                else:
                    # Search up from cwd
                    search_dir = cwd
                    for _ in range(6):
                        test_path = os.path.join(search_dir, models_path)
                        if os.path.exists(test_path):
                            project_root = search_dir
                            break
                        parent = os.path.dirname(search_dir)
                        if parent == search_dir:
                            break
                        search_dir = parent
            
            if project_root:
                models_path = os.path.join(project_root, models_path)
            else:
                # Fallback: use relative to current file (4 levels up)
                project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(current_file))))
                models_path = os.path.join(project_root, models_path)
        
        self.models_path = Path(models_path)
        self.cache: Dict[str, EnhancedSalesForecaster] = {}
        self.outlet_info = {
            'PP001': {'city': 'Mumbai'},
            'PP002': {'city': 'Mumbai'},
            'PP003': {'city': 'Delhi'},
            'PP004': {'city': 'Bangalore'},
            'PP005': {'city': 'Pune'},
        }
    
    def load_model(self, outlet_code: str) -> EnhancedSalesForecaster:
        """Load model from cache or disk."""
        
        if outlet_code in self.cache:
            return self.cache[outlet_code]
        
        # Load from disk
        model_path = self.models_path / f"{outlet_code}_enhanced.pkl"
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        forecaster = EnhancedSalesForecaster(outlet_code, feature_set='full')
        forecaster.load_model(str(model_path))
        
        # Cache it
        self.cache[outlet_code] = forecaster
        
        return forecaster
    
    def get_city(self, outlet_code: str) -> str:
        """Get city name for outlet."""
        return self.outlet_info.get(outlet_code, {}).get('city', 'Unknown')
    
    def clear_cache(self):
        """Clear model cache."""
        self.cache.clear()


# Global model cache instance
model_cache = ModelCache("backend/ml/models/saved")
