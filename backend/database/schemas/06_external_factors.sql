-- ============================================================================
-- K2 AI QSR Platform - External Factors Schema
-- ============================================================================
-- This file contains tables for external factors that influence sales:
-- weather data, holidays/events, and competitor information
-- ============================================================================

-- Weather data: Weather conditions that may affect sales
CREATE TABLE weather_data (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    weather_date DATE NOT NULL,
    weather_hour INTEGER, -- Hour of day (0-23) for hourly data, NULL for daily
    
    -- Temperature
    temperature_celsius DECIMAL(5, 2), -- Temperature in Celsius
    temperature_fahrenheit DECIMAL(5, 2), -- Temperature in Fahrenheit
    feels_like_celsius DECIMAL(5, 2), -- Feels-like temperature
    
    -- Weather conditions
    condition VARCHAR(100), -- 'sunny', 'cloudy', 'rainy', 'stormy', 'snowy', etc.
    condition_code VARCHAR(50), -- Weather service condition code
    humidity_percentage DECIMAL(5, 2), -- Humidity percentage (0-100)
    wind_speed_kmh DECIMAL(6, 2), -- Wind speed in km/h
    wind_direction_degrees INTEGER, -- Wind direction in degrees (0-360)
    precipitation_mm DECIMAL(6, 2), -- Precipitation in millimeters
    
    -- Visibility and pressure
    visibility_km DECIMAL(6, 2), -- Visibility in kilometers
    pressure_hpa DECIMAL(7, 2), -- Atmospheric pressure in hectopascals
    
    -- Air quality (optional)
    air_quality_index INTEGER, -- AQI value
    air_quality_category VARCHAR(50), -- 'good', 'moderate', 'unhealthy', etc.
    
    -- Data source
    data_source VARCHAR(100), -- 'openweathermap', 'weather_api', 'manual', etc.
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_weather_hour CHECK (weather_hour IS NULL OR (weather_hour >= 0 AND weather_hour <= 23)),
    CONSTRAINT chk_temperature_celsius CHECK (temperature_celsius IS NULL OR (temperature_celsius >= -50 AND temperature_celsius <= 60)),
    CONSTRAINT chk_humidity CHECK (humidity_percentage IS NULL OR (humidity_percentage >= 0 AND humidity_percentage <= 100)),
    CONSTRAINT chk_wind_speed CHECK (wind_speed_kmh IS NULL OR wind_speed_kmh >= 0),
    CONSTRAINT chk_wind_direction CHECK (wind_direction_degrees IS NULL OR (wind_direction_degrees >= 0 AND wind_direction_degrees <= 360)),
    CONSTRAINT chk_precipitation CHECK (precipitation_mm IS NULL OR precipitation_mm >= 0),
    CONSTRAINT chk_visibility CHECK (visibility_km IS NULL OR visibility_km >= 0),
    CONSTRAINT chk_pressure CHECK (pressure_hpa IS NULL OR pressure_hpa >= 0),
    CONSTRAINT chk_air_quality_index CHECK (air_quality_index IS NULL OR air_quality_index >= 0),
    CONSTRAINT uq_outlet_date_hour UNIQUE (outlet_id, weather_date, weather_hour)
);

-- Holidays and events: Festivals, holidays, and special events affecting sales
CREATE TABLE holidays_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_name VARCHAR(255) NOT NULL,
    event_date DATE NOT NULL,
    event_type VARCHAR(50) NOT NULL, -- 'national_holiday', 'regional_holiday', 'festival', 'sports_event', 'local_event', 'other'
    country VARCHAR(100),
    state VARCHAR(100),
    city VARCHAR(100),
    
    -- Impact on sales
    expected_sales_impact VARCHAR(50), -- 'increase', 'decrease', 'neutral', 'unknown'
    impact_percentage DECIMAL(5, 2), -- Expected percentage change in sales (-100 to 100)
    is_recurring BOOLEAN DEFAULT FALSE, -- TRUE if this event repeats annually
    recurrence_pattern VARCHAR(100), -- Description of recurrence (e.g., 'Every year on same date')
    
    -- Event details
    description TEXT,
    duration_days INTEGER DEFAULT 1, -- Number of days the event lasts
    start_date DATE, -- If event spans multiple days
    end_date DATE,
    
    -- Metadata
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_event_type CHECK (
        event_type IN ('national_holiday', 'regional_holiday', 'festival', 'sports_event', 'local_event', 'school_holiday', 'other')
    ),
    CONSTRAINT chk_expected_impact CHECK (
        expected_sales_impact IS NULL OR expected_sales_impact IN ('increase', 'decrease', 'neutral', 'unknown')
    ),
    CONSTRAINT chk_impact_percentage CHECK (
        impact_percentage IS NULL OR (impact_percentage >= -100 AND impact_percentage <= 100)
    ),
    CONSTRAINT chk_duration_days CHECK (duration_days > 0),
    CONSTRAINT chk_event_dates CHECK (
        end_date IS NULL OR start_date IS NULL OR end_date >= start_date
    )
);

-- Competitor outlets: Information about nearby competing restaurants
CREATE TABLE competitor_outlets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE, -- Our outlet
    competitor_name VARCHAR(255) NOT NULL,
    competitor_type VARCHAR(50), -- 'pizza', 'fast_food', 'restaurant', 'cafe', 'other'
    distance_km DECIMAL(6, 2), -- Distance from our outlet in kilometers
    
    -- Location
    address TEXT,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    city VARCHAR(100),
    
    -- Competitive information
    price_range VARCHAR(50), -- 'budget', 'mid_range', 'premium', 'luxury'
    rating DECIMAL(3, 2), -- Average rating (0-5)
    review_count INTEGER, -- Number of reviews
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE, -- TRUE if competitor is still operating
    notes TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_competitor_type CHECK (
        competitor_type IS NULL OR competitor_type IN ('pizza', 'fast_food', 'restaurant', 'cafe', 'bakery', 'other')
    ),
    CONSTRAINT chk_distance CHECK (distance_km IS NULL OR distance_km >= 0),
    CONSTRAINT chk_latitude_comp CHECK (latitude IS NULL OR (latitude >= -90 AND latitude <= 90)),
    CONSTRAINT chk_longitude_comp CHECK (longitude IS NULL OR (longitude >= -180 AND longitude <= 180)),
    CONSTRAINT chk_rating CHECK (rating IS NULL OR (rating >= 0 AND rating <= 5)),
    CONSTRAINT chk_review_count CHECK (review_count IS NULL OR review_count >= 0)
);

-- Indexes for performance
CREATE INDEX idx_weather_data_outlet_id ON weather_data(outlet_id);
CREATE INDEX idx_weather_data_date ON weather_data(weather_date);
CREATE INDEX idx_weather_data_date_hour ON weather_data(weather_date, weather_hour) WHERE weather_hour IS NOT NULL;
CREATE INDEX idx_weather_data_condition ON weather_data(condition);
CREATE INDEX idx_weather_data_temperature ON weather_data(temperature_celsius);

CREATE INDEX idx_holidays_events_date ON holidays_events(event_date);
CREATE INDEX idx_holidays_events_type ON holidays_events(event_type);
CREATE INDEX idx_holidays_events_city ON holidays_events(city);
CREATE INDEX idx_holidays_events_state ON holidays_events(state);
CREATE INDEX idx_holidays_events_country ON holidays_events(country);
CREATE INDEX idx_holidays_events_is_recurring ON holidays_events(is_recurring);
CREATE INDEX idx_holidays_events_date_range ON holidays_events(start_date, end_date) WHERE start_date IS NOT NULL;

CREATE INDEX idx_competitor_outlets_outlet_id ON competitor_outlets(outlet_id);
CREATE INDEX idx_competitor_outlets_competitor_name ON competitor_outlets(competitor_name);
CREATE INDEX idx_competitor_outlets_distance ON competitor_outlets(distance_km);
CREATE INDEX idx_competitor_outlets_location ON competitor_outlets(latitude, longitude) WHERE latitude IS NOT NULL;

-- Comments for documentation
COMMENT ON TABLE weather_data IS 'Weather conditions data that may influence customer behavior and sales';
COMMENT ON TABLE holidays_events IS 'Holidays, festivals, and events that affect sales patterns';
COMMENT ON TABLE competitor_outlets IS 'Information about nearby competing restaurants and their characteristics';

COMMENT ON COLUMN weather_data.weather_hour IS 'Hour of day (0-23) for hourly weather data, NULL for daily aggregates';
COMMENT ON COLUMN holidays_events.expected_sales_impact IS 'Expected impact on sales: increase, decrease, neutral, unknown';
COMMENT ON COLUMN holidays_events.impact_percentage IS 'Expected percentage change in sales (-100 to 100)';
COMMENT ON COLUMN competitor_outlets.distance_km IS 'Distance from our outlet in kilometers (for proximity analysis)';

-- Triggers to update updated_at timestamp
CREATE TRIGGER update_weather_data_updated_at
    BEFORE UPDATE ON weather_data
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_holidays_events_updated_at
    BEFORE UPDATE ON holidays_events
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_competitor_outlets_updated_at
    BEFORE UPDATE ON competitor_outlets
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

