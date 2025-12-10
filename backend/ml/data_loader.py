"""
Data Loader for K2 AI ML Models
Handles all database queries and data preparation
"""

from typing import Optional
from sqlalchemy import text, Engine
from sqlalchemy.exc import OperationalError
import pandas as pd
from datetime import datetime

from backend.core.database import get_db_engine
from backend.ml.config import (
    DATA_START_DATE, DATA_END_DATE, TRAIN_END_DATE,
    VAL_START_DATE, VAL_END_DATE, TEST_START_DATE, TEST_END_DATE,
    EXPECTED_DAYS
)


class DataLoader:
    """
    Load and prepare data from PostgreSQL database.
    
    Uses the unified database connection from backend.core.database
    for consistent connection pooling and error handling.
    """
    
    def __init__(self, engine: Optional[Engine] = None):
        """
        Initialize data loader with database connection.
        
        Args:
            engine: Optional SQLAlchemy Engine. If not provided, uses
                   the shared engine from backend.core.database
        """
        try:
            # Use provided engine or get shared engine
            self.engine = engine if engine is not None else get_db_engine()
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("✓ Database connected (SQLAlchemy)")
        except OperationalError as e:
            error_msg = str(e)
            if "Connection refused" in error_msg or "localhost" in error_msg:
                raise ConnectionError(
                    f"Failed to connect to database. "
                    f"DATABASE_URL might be incorrect or pointing to localhost.\n"
                    f"Original error: {error_msg}"
                ) from e
            raise
    
    def get_data_summary(self):
        """Get high-level data summary"""
        summary = {}
        
        # Date range
        summary['date_range'] = f"{DATA_START_DATE} to {DATA_END_DATE}"
        summary['total_days'] = EXPECTED_DAYS
        
        # Orders
        query = text("""
            SELECT 
                COUNT(*) as total_orders,
                SUM(total_amount) as total_revenue,
                AVG(total_amount) as avg_order_value,
                MIN(order_timestamp) as first_order,
                MAX(order_timestamp) as last_order
            FROM orders
            WHERE order_timestamp::date BETWEEN :start_date AND :end_date
        """)
        result = pd.read_sql(query, self.engine, params={
            'start_date': DATA_START_DATE, 
            'end_date': DATA_END_DATE
        })
        summary.update(result.iloc[0].to_dict())
        
        # Outlets
        query = text("SELECT COUNT(*) as outlet_count FROM outlets WHERE operational_status = 'active'")
        result = pd.read_sql(query, self.engine)
        summary['outlet_count'] = result['outlet_count'].iloc[0]
        
        # Tables check
        tables = [
            'orders', 'order_items', 'daily_sales_summary', 'hourly_sales_summary',
            'weather_data', 'holidays_events', 'inventory', 'menu_items', 'outlets'
        ]
        
        summary['tables'] = {}
        for table in tables:
            query = text(f"SELECT COUNT(*) as count FROM {table}")
            try:
                result = pd.read_sql(query, self.engine)
                summary['tables'][table] = result['count'].iloc[0]
            except Exception as e:
                summary['tables'][table] = f"Error: {str(e)}"
        
        return summary
    
    def load_daily_sales(self, outlet_id=None, split='all'):
        """
        Load daily sales data
        
        Args:
            outlet_id: Filter by specific outlet (None = all outlets)
            split: 'all', 'train', 'val', or 'test'
        """
        # Determine date range based on split
        if split == 'train':
            start_date = DATA_START_DATE
            end_date = TRAIN_END_DATE
        elif split == 'val':
            start_date = VAL_START_DATE
            end_date = VAL_END_DATE
        elif split == 'test':
            start_date = TEST_START_DATE
            end_date = TEST_END_DATE
        else:
            start_date = DATA_START_DATE
            end_date = DATA_END_DATE
        
        if outlet_id:
            query = text("""
                SELECT 
                    dss.summary_date as ds,
                    dss.outlet_id,
                    o.outlet_code,
                    o.name as outlet_name,
                    o.city,
                    dss.total_orders,
                    dss.total_revenue as y,
                    dss.average_order_value,
                    dss.day_of_week,
                    dss.is_weekend,
                    dss.is_holiday,
                    dss.dine_in_orders,
                    dss.delivery_orders,
                    dss.takeaway_orders
                FROM daily_sales_summary dss
                JOIN outlets o ON dss.outlet_id = o.id
                WHERE dss.summary_date BETWEEN :start_date AND :end_date
                    AND dss.outlet_id = :outlet_id
                ORDER BY dss.summary_date, o.outlet_code
            """)
            params = {
                'start_date': start_date,
                'end_date': end_date,
                'outlet_id': outlet_id
            }
        else:
            query = text("""
                SELECT 
                    dss.summary_date as ds,
                    dss.outlet_id,
                    o.outlet_code,
                    o.name as outlet_name,
                    o.city,
                    dss.total_orders,
                    dss.total_revenue as y,
                    dss.average_order_value,
                    dss.day_of_week,
                    dss.is_weekend,
                    dss.is_holiday,
                    dss.dine_in_orders,
                    dss.delivery_orders,
                    dss.takeaway_orders
                FROM daily_sales_summary dss
                JOIN outlets o ON dss.outlet_id = o.id
                WHERE dss.summary_date BETWEEN :start_date AND :end_date
                ORDER BY dss.summary_date, o.outlet_code
            """)
            params = {
                'start_date': start_date,
                'end_date': end_date
            }
        
        df = pd.read_sql(query, self.engine, params=params)
        df['ds'] = pd.to_datetime(df['ds'])
        
        return df
    
    def load_weather_data(self):
        """Load weather data for all outlets"""
        query = text("""
            SELECT 
                wd.weather_date as ds,
                wd.outlet_id,
                o.city,
                wd.temperature_celsius as temp,
                wd.humidity_percentage as humidity,
                wd.precipitation_mm as rain,
                wd.condition,
                wd.air_quality_index as aqi
            FROM weather_data wd
            JOIN outlets o ON wd.outlet_id = o.id
            WHERE wd.weather_date BETWEEN :start_date AND :end_date
        """)
        
        df = pd.read_sql(query, self.engine, params={
            'start_date': DATA_START_DATE,
            'end_date': DATA_END_DATE
        })
        df['ds'] = pd.to_datetime(df['ds'])
        
        return df
    
    def load_holidays(self):
        """Load holidays and events"""
        query = text("""
            SELECT 
                event_date as ds,
                event_name as holiday_name,
                event_type,
                impact_percentage
            FROM holidays_events
            WHERE event_date BETWEEN :start_date AND :end_date
                AND is_active = true
        """)
        
        df = pd.read_sql(query, self.engine, params={
            'start_date': DATA_START_DATE,
            'end_date': DATA_END_DATE
        })
        df['ds'] = pd.to_datetime(df['ds'])
        
        return df
    
    def get_outlets(self):
        """Get list of all active outlets"""
        query = text("""
            SELECT 
                id,
                outlet_code,
                name,
                city,
                state
            FROM outlets
            WHERE operational_status = 'active'
            ORDER BY outlet_code
        """)
        
        return pd.read_sql(query, self.engine)
    
    def close(self):
        """Close database connection"""
        self.engine.dispose()
        print("✓ Database connection closed")


if __name__ == "__main__":
    # Test the data loader
    print("="*70)
    print("DATA LOADER TEST")
    print("="*70)
    
    loader = DataLoader()
    
    # Get summary
    print("\nData Summary:")
    summary = loader.get_data_summary()
    print(f"  Date Range: {summary['date_range']}")
    print(f"  Total Days: {summary['total_days']}")
    print(f"  Total Orders: {summary['total_orders']:,}")
    print(f"  Total Revenue: ₹{summary['total_revenue']:,.2f}")
    print(f"  Avg Order Value: ₹{summary['avg_order_value']:,.2f}")
    print(f"  Outlets: {summary['outlet_count']}")
    
    print("\nTable Record Counts:")
    for table, count in summary['tables'].items():
        print(f"  {table:25s}: {count:>10}")
    
    # Test loading data
    print("\nTesting data load...")
    daily_sales = loader.load_daily_sales(split='all')
    print(f"✓ Loaded {len(daily_sales)} daily sales records")
    
    weather = loader.load_weather_data()
    print(f"✓ Loaded {len(weather)} weather records")
    
    holidays = loader.load_holidays()
    print(f"✓ Loaded {len(holidays)} holiday records")
    
    outlets = loader.get_outlets()
    print(f"✓ Loaded {len(outlets)} outlets")
    
    loader.close()
    
    print("\n✓ Data loader test complete!")
