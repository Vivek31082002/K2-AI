"""
Channel Forecasting Model

Predicts revenue split across sales channels:
- Dine-In (offline)
- Delivery (online via Swiggy/Zomato/own app)
- Takeaway (offline pickup)

Business Use Cases:
- Optimize delivery partner allocation
- Channel-specific marketing decisions
- Staffing per channel
- Commission cost optimization
- Channel growth analysis

Author: K2 AI Team
Date: December 2024
"""

import pandas as pd
import numpy as np
from prophet import Prophet
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import pickle
from pathlib import Path
from sqlalchemy import Engine

from backend.core.database import get_db_engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChannelForecaster:
    """
    Forecasts revenue by sales channel.
    
    Channels:
    - dine_in: Customer eats in restaurant
    - delivery: Online order, home delivery
    - takeaway: Customer pickup
    """
    
    def __init__(self, outlet_code: str, engine: Optional[Engine] = None):
        self.outlet_code = outlet_code
        self.engine: Engine = engine if engine is not None else get_db_engine()
        self.models = {}  # One model per channel
        self.channel_patterns = {}
        self.metrics = {}
        
        # Channel definitions
        self.channels = ['dine_in', 'delivery', 'takeaway']
        
        # Outlet city mapping
        self.outlet_cities = {
            'PP001': 'Mumbai',
            'PP002': 'Mumbai',
            'PP003': 'Delhi',
            'PP004': 'Bangalore',
            'PP005': 'Pune'
        }
        
        logger.info(f"Initialized ChannelForecaster for {outlet_code}")
    
    def generate_sample_channel_data(self, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Generate realistic sample channel data.
        
        Patterns:
        - Dine-in: Higher on weekends, lunch/dinner peaks
        - Delivery: Higher in evenings, rainy days, weekdays
        - Takeaway: Steady, slight weekend boost
        """
        
        logger.info("Generating sample channel data...")
        
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Base revenue distribution (typical QSR)
        base_mix = {
            'dine_in': 0.45,    # 45% dine-in
            'delivery': 0.35,   # 35% delivery
            'takeaway': 0.20    # 20% takeaway
        }
        
        # Daily base revenue
        base_daily_revenue = {
            'weekday': 280000,
            'weekend': 420000
        }
        
        data = []
        
        for date in dates:
            is_weekend = date.dayofweek in [5, 6]
            day_num = (date - dates[0]).days
            
            # Total daily revenue
            if is_weekend:
                total_revenue = base_daily_revenue['weekend']
            else:
                total_revenue = base_daily_revenue['weekday']
            
            # Add seasonal variation
            total_revenue *= np.random.uniform(0.92, 1.08)
            
            # Channel distribution varies by day type
            if is_weekend:
                # Weekends: More dine-in, less delivery
                channel_mix = {
                    'dine_in': 0.52,   # 52% dine-in (families)
                    'delivery': 0.28,  # 28% delivery
                    'takeaway': 0.20   # 20% takeaway
                }
            else:
                # Weekdays: More delivery, less dine-in
                channel_mix = {
                    'dine_in': 0.40,   # 40% dine-in
                    'delivery': 0.40,  # 40% delivery (office orders)
                    'takeaway': 0.20   # 20% takeaway
                }
            
            # Simulate rainy day (random 15% of days)
            if np.random.random() < 0.15:
                # Rainy day: Much more delivery, less dine-in
                channel_mix = {
                    'dine_in': 0.25,
                    'delivery': 0.60,
                    'takeaway': 0.15
                }
            
            # Add trends over time
            # Delivery growing +2% per month
            # Dine-in declining -1% per month
            months_elapsed = day_num / 30
            
            delivery_growth = 1 + (0.02 * months_elapsed)
            dine_in_decline = 1 - (0.01 * months_elapsed)
            
            # Calculate channel revenues
            for channel in self.channels:
                revenue = total_revenue * channel_mix[channel]
                
                # Apply trends
                if channel == 'delivery':
                    revenue *= delivery_growth
                elif channel == 'dine_in':
                    revenue *= dine_in_decline
                
                # Add randomness
                revenue *= np.random.uniform(0.95, 1.05)
                
                # Orders (different avg order values per channel)
                avg_order_value = {
                    'dine_in': 520,    # Higher (multiple items)
                    'delivery': 450,   # Medium
                    'takeaway': 380    # Lower (single items)
                }
                
                order_count = int(revenue / avg_order_value[channel])
                
                data.append({
                    'date': date.date(),
                    'channel': channel,
                    'revenue': revenue,
                    'order_count': order_count,
                    'is_weekend': is_weekend
                })
        
        df = pd.DataFrame(data)
        logger.info(f"Generated {len(df)} channel-day records")
        
        return df
    
    def load_channel_data(self, start_date: str, end_date: str, use_sample: bool = True) -> pd.DataFrame:
        """
        Load channel sales data from database or generate sample.
        
        Returns:
            DataFrame with columns: date, channel, revenue, order_count
        """
        
        if use_sample:
            return self.generate_sample_channel_data(start_date, end_date)
        
        # Real database query (uncomment when you have real data)
        """
        query = '''
        SELECT 
            DATE(o.order_datetime) as date,
            o.channel_type as channel,
            SUM(o.total_amount) as revenue,
            COUNT(DISTINCT o.id) as order_count
        FROM orders o
        JOIN outlets out ON o.outlet_id = out.id
        WHERE out.outlet_code = :outlet_code
          AND DATE(o.order_datetime) BETWEEN :start_date AND :end_date
          AND o.channel_type IN ('dine_in', 'delivery', 'takeaway')
        GROUP BY date, channel
        ORDER BY date, channel
        '''
        
        df = pd.read_sql_query(
            query, 
            self.engine, 
            params={
                'outlet_code': self.outlet_code,
                'start_date': start_date,
                'end_date': end_date
            }
        )
        
        logger.info(f"Loaded {len(df)} channel-day records from database")
        
        return df
        """
        return pd.DataFrame()
    
    def prepare_features(self, df: pd.DataFrame, channel: str) -> pd.DataFrame:
        """
        Prepare features for a specific channel.
        """
        
        # Filter to specific channel
        channel_df = df[df['channel'] == channel].copy()
        
        if len(channel_df) == 0:
            logger.warning(f"No data for channel {channel}")
            return pd.DataFrame()
        
        # Prophet format
        channel_df['ds'] = pd.to_datetime(channel_df['date'])
        channel_df['y'] = channel_df['revenue']
        
        # Temporal features
        channel_df['day_of_week'] = channel_df['ds'].dt.dayofweek
        channel_df['is_weekend'] = channel_df['ds'].dt.dayofweek.isin([5, 6]).astype(int)
        channel_df['month'] = channel_df['ds'].dt.month
        
        # Sort and add lag features
        channel_df = channel_df.sort_values('ds').reset_index(drop=True)
        
        channel_df['revenue_lag_7'] = channel_df['y'].shift(7)
        channel_df['revenue_lag_14'] = channel_df['y'].shift(14)
        channel_df['revenue_rolling_7'] = channel_df['y'].rolling(window=7, min_periods=1).mean()
        
        # Fill NaN
        channel_df = channel_df.fillna(channel_df['y'].median())
        
        return channel_df
    
    def train_channel_model(self, df: pd.DataFrame, channel: str) -> Optional[Prophet]:
        """
        Train Prophet model for a specific channel.
        """
        
        channel_df = self.prepare_features(df, channel)
        
        if len(channel_df) < 30:
            logger.warning(f"Insufficient data for {channel}: {len(channel_df)} days")
            return None
        
        # Initialize Prophet
        model = Prophet(
            daily_seasonality=False,
            weekly_seasonality=True,
            yearly_seasonality=False,
            interval_width=0.80,
            changepoint_prior_scale=0.05
        )
        
        # Add regressors
        for reg in ['is_weekend', 'revenue_rolling_7']:
            if reg in channel_df.columns:
                model.add_regressor(reg)
        
        # Train
        try:
            model.fit(channel_df[['ds', 'y', 'is_weekend', 'revenue_rolling_7']])
            
            # Store channel patterns
            self.channel_patterns[channel] = {
                'avg_revenue': channel_df['y'].mean(),
                'avg_orders': channel_df['order_count'].mean() if 'order_count' in channel_df else 0,
                'weekend_boost': channel_df[channel_df['is_weekend'] == 1]['y'].mean() / 
                                channel_df[channel_df['is_weekend'] == 0]['y'].mean()
            }
            
            return model
        except Exception as e:
            logger.error(f"Training failed for {channel}: {e}")
            return None
    
    def train(self, df: pd.DataFrame) -> Dict:
        """
        Train models for all channels.
        """
        
        logger.info(f"Training channel forecasting models...")
        start_time = datetime.now()
        
        trained_count = 0
        failed_channels = []
        
        for channel in self.channels:
            logger.info(f"  Training {channel} model...")
            
            model = self.train_channel_model(df, channel)
            
            if model is not None:
                self.models[channel] = model
                trained_count += 1
                logger.info(f"    ✓ {channel} trained")
            else:
                failed_channels.append(channel)
        
        train_time = (datetime.now() - start_time).total_seconds()
        
        self.metrics = {
            'channels_trained': trained_count,
            'channels_failed': len(failed_channels),
            'train_time': train_time,
            'failed_channels': failed_channels
        }
        
        logger.info(f"✓ Training complete in {train_time:.1f}s")
        logger.info(f"  Trained: {trained_count} channels")
        
        return self.metrics
    
    def predict_channel(self, channel: str, periods: int = 7) -> Optional[pd.DataFrame]:
        """
        Predict revenue for a specific channel.
        """
        
        if channel not in self.models:
            logger.warning(f"No trained model for {channel}")
            return None
        
        model = self.models[channel]
        patterns = self.channel_patterns.get(channel, {})
        
        # Create future dataframe
        future = model.make_future_dataframe(periods=periods)
        
        # Add regressors
        future['is_weekend'] = future['ds'].dt.dayofweek.isin([5, 6]).astype(int)
        future['revenue_rolling_7'] = patterns.get('avg_revenue', 100000)
        
        # Predict
        forecast = model.predict(future)
        
        # Get only future predictions
        forecast = forecast.tail(periods)
        
        # Add metadata
        forecast['channel'] = channel
        forecast['predicted_revenue'] = forecast['yhat'].clip(lower=0)
        
        # Estimate orders
        avg_order_value = {
            'dine_in': 520,
            'delivery': 450,
            'takeaway': 380
        }
        
        forecast['predicted_orders'] = (forecast['predicted_revenue'] / avg_order_value[channel]).astype(int)
        
        return forecast[['ds', 'channel', 'predicted_revenue', 'predicted_orders', 
                        'yhat_lower', 'yhat_upper']]
    
    def predict_all_channels(self, periods: int = 7) -> pd.DataFrame:
        """
        Predict revenue for all channels.
        """
        
        all_predictions = []
        
        for channel in self.channels:
            pred = self.predict_channel(channel, periods)
            if pred is not None:
                all_predictions.append(pred)
        
        if not all_predictions:
            return pd.DataFrame()
        
        return pd.concat(all_predictions, ignore_index=True)
    
    def calculate_channel_mix(self, predictions: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate percentage distribution by channel.
        """
        
        # Group by date and calculate totals
        daily_totals = predictions.groupby('ds').agg({
            'predicted_revenue': 'sum'
        }).reset_index()
        daily_totals.columns = ['ds', 'total_revenue']
        
        # Merge and calculate percentages
        predictions = predictions.merge(daily_totals, on='ds')
        predictions['percentage'] = (predictions['predicted_revenue'] / predictions['total_revenue'] * 100).round(1)
        
        return predictions
    
    def analyze_channel_trends(self, predictions: pd.DataFrame) -> Dict:
        """
        Analyze channel trends over forecast period.
        """
        
        trends = {}
        
        for channel in self.channels:
            channel_data = predictions[predictions['channel'] == channel]
            
            if len(channel_data) >= 2:
                first_week = channel_data.head(3)['predicted_revenue'].mean()
                last_week = channel_data.tail(3)['predicted_revenue'].mean()
                
                trend_pct = ((last_week - first_week) / first_week * 100) if first_week > 0 else 0
                
                trends[channel] = {
                    'trend_percentage': round(trend_pct, 1),
                    'direction': 'growing' if trend_pct > 2 else 'declining' if trend_pct < -2 else 'stable',
                    'avg_daily_revenue': round(channel_data['predicted_revenue'].mean(), 2),
                    'avg_daily_orders': int(channel_data['predicted_orders'].mean())
                }
        
        return trends
    
    def generate_insights(self, predictions: pd.DataFrame, trends: Dict) -> Dict:
        """
        Generate actionable channel insights.
        """
        
        # Calculate overall channel mix
        channel_totals = predictions.groupby('channel')['predicted_revenue'].sum()
        total = channel_totals.sum()
        channel_mix = (channel_totals / total * 100).round(1).to_dict()
        
        # Identify dominant channel
        dominant_channel = channel_totals.idxmax()
        dominant_pct = channel_mix[dominant_channel]
        
        # Growth analysis
        growing_channels = [ch for ch, data in trends.items() if data['direction'] == 'growing']
        declining_channels = [ch for ch, data in trends.items() if data['direction'] == 'declining']
        
        insights = {
            'outlet_code': self.outlet_code,
            'city': self.outlet_cities.get(self.outlet_code, 'Unknown'),
            'forecast_period': f"{predictions['ds'].min()} to {predictions['ds'].max()}",
            'channel_mix': channel_mix,
            'dominant_channel': dominant_channel,
            'dominant_percentage': dominant_pct,
            'growing_channels': growing_channels,
            'declining_channels': declining_channels,
            'trends': trends,
            'total_predicted_revenue': float(total)
        }
        
        return insights
    
    def generate_recommendations(self, insights: Dict) -> List[str]:
        """
        Generate actionable recommendations.
        """
        
        recommendations = []
        
        # Dominant channel
        dominant = insights['dominant_channel'].replace('_', '-')
        dominant_pct = insights['dominant_percentage']
        recommendations.append(
            f"📊 {dominant.title()} is dominant channel ({dominant_pct:.1f}% of revenue). "
            f"Optimize operations for this channel."
        )
        
        # Growing channels
        if insights['growing_channels']:
            for channel in insights['growing_channels']:
                trend = insights['trends'][channel]
                recommendations.append(
                    f"📈 {channel.replace('_', '-').title()} growing at {trend['trend_percentage']:+.1f}%. "
                    f"Invest in {channel} infrastructure and marketing."
                )
        
        # Declining channels
        if insights['declining_channels']:
            for channel in insights['declining_channels']:
                trend = insights['trends'][channel]
                recommendations.append(
                    f"📉 {channel.replace('_', '-').title()} declining {trend['trend_percentage']:.1f}%. "
                    f"Investigate issues or run promotions to boost."
                )
        
        # Delivery-specific
        if 'delivery' in insights['channel_mix']:
            delivery_pct = insights['channel_mix']['delivery']
            if delivery_pct > 40:
                recommendations.append(
                    f"🏍️ High delivery volume ({delivery_pct:.1f}%). "
                    f"Ensure adequate delivery partners and optimize packaging."
                )
        
        # Dine-in specific
        if 'dine_in' in insights['channel_mix']:
            dine_in_pct = insights['channel_mix']['dine_in']
            if dine_in_pct < 35:
                recommendations.append(
                    f"🍽️ Low dine-in volume ({dine_in_pct:.1f}%). "
                    f"Improve in-restaurant experience or run dine-in promotions."
                )
        
        return recommendations
    
    def save_models(self, path: str):
        """Save all trained models."""
        
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'wb') as f:
            pickle.dump({
                'models': self.models,
                'channel_patterns': self.channel_patterns,
                'metrics': self.metrics,
                'outlet_code': self.outlet_code
            }, f)
        
        logger.info(f"✓ Saved {len(self.models)} channel models: {path}")
    
    def load_models(self, path: str):
        """Load trained models."""
        
        with open(path, 'rb') as f:
            data = pickle.load(f)
            self.models = data['models']
            self.channel_patterns = data.get('channel_patterns', {})
            self.metrics = data.get('metrics', {})
        
        logger.info(f"✓ Loaded {len(self.models)} channel models: {path}")


# Example usage
if __name__ == '__main__':
    print("=" * 80)
    print("CHANNEL FORECASTING MODEL - TEST RUN")
    print("=" * 80)
    
    # Initialize
    outlet_code = 'PP001'
    forecaster = ChannelForecaster(outlet_code)
    
    # Load data
    print(f"\n[1/5] Loading channel data for {outlet_code}...")
    df = forecaster.load_channel_data('2024-07-01', '2024-12-10', use_sample=True)
    print(f"✓ Loaded {len(df)} channel-day records")
    print(f"  Channels: {df['channel'].unique().tolist()}")
    
    # Train models
    print(f"\n[2/5] Training channel models...")
    metrics = forecaster.train(df)
    print(f"✓ Models trained: {metrics['channels_trained']}")
    
    # Predict all channels
    print(f"\n[3/5] Generating 7-day forecast...")
    predictions = forecaster.predict_all_channels(periods=7)
    predictions = forecaster.calculate_channel_mix(predictions)
    print(f"✓ Predictions generated: {len(predictions)} channel-days")
    
    # Show sample predictions
    print(f"\n[4/5] Sample forecast (Day 1):")
    day1 = predictions[predictions['ds'] == predictions['ds'].min()]
    for _, row in day1.iterrows():
        print(f"  {row['channel']:12} ₹{row['predicted_revenue']:,.0f} ({row['percentage']:.1f}%)")
    
    # Insights
    print(f"\n[5/5] Generating insights...")
    trends = forecaster.analyze_channel_trends(predictions)
    insights = forecaster.generate_insights(predictions, trends)
    recommendations = forecaster.generate_recommendations(insights)
    
    print(f"\n✓ CHANNEL MIX:")
    for channel, pct in insights['channel_mix'].items():
        print(f"  {channel:12} {pct:.1f}%")
    
    print(f"\n✓ TRENDS:")
    for channel, data in trends.items():
        print(f"  {channel:12} {data['direction']:10} ({data['trend_percentage']:+.1f}%)")
    
    print(f"\n✓ RECOMMENDATIONS:")
    for i, rec in enumerate(recommendations, 1):
        print(f"  {i}. {rec}")
    
    # Save
    print(f"\n[6/6] Saving models...")
    model_path = f'backend/ml/models/saved/{outlet_code}_channel.pkl'
    forecaster.save_models(model_path)
    print(f"✓ Models saved: {model_path}")
    
    print("\n" + "=" * 80)
    print("✅ TEST COMPLETE! Channel forecasting is working!")
    print("=" * 80)
