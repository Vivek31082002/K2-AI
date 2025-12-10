-- ============================================================================
-- K2 AI QSR Platform - Forecasting and Analytics Schema
-- ============================================================================
-- This file contains tables for AI-generated forecasts, predictions,
-- and recommendations for sales, demand, inventory, and staffing
-- ============================================================================

-- Sales forecasts: AI-generated sales predictions with confidence intervals
CREATE TABLE sales_forecasts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    forecast_date DATE NOT NULL,
    forecast_type VARCHAR(50) NOT NULL, -- 'daily', 'hourly', 'weekly', 'monthly'
    forecast_hour INTEGER, -- For hourly forecasts (0-23), NULL for daily/weekly/monthly
    
    -- Forecasted values
    predicted_revenue DECIMAL(10, 2) NOT NULL,
    predicted_orders INTEGER NOT NULL,
    predicted_items_sold INTEGER,
    
    -- Confidence intervals
    revenue_lower_bound DECIMAL(10, 2), -- Lower bound of confidence interval
    revenue_upper_bound DECIMAL(10, 2), -- Upper bound of confidence interval
    confidence_level DECIMAL(5, 2) DEFAULT 0.95, -- Confidence level (e.g., 0.95 for 95%)
    
    -- Model information
    model_version VARCHAR(50), -- Version of the ML model used
    model_type VARCHAR(50), -- 'time_series', 'regression', 'neural_network', etc.
    features_used TEXT[], -- Array of feature names used in prediction
    
    -- Timing dimensions (for reference)
    day_of_week INTEGER,
    month_of_year INTEGER,
    quarter INTEGER,
    year INTEGER,
    is_weekend BOOLEAN,
    is_holiday BOOLEAN DEFAULT FALSE,
    
    -- Metadata
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_forecast_type CHECK (
        forecast_type IN ('daily', 'hourly', 'weekly', 'monthly', 'quarterly')
    ),
    CONSTRAINT chk_forecast_hour CHECK (
        forecast_hour IS NULL OR (forecast_hour >= 0 AND forecast_hour <= 23)
    ),
    CONSTRAINT chk_predicted_revenue CHECK (predicted_revenue >= 0),
    CONSTRAINT chk_predicted_orders CHECK (predicted_orders >= 0),
    CONSTRAINT chk_predicted_items CHECK (predicted_items_sold IS NULL OR predicted_items_sold >= 0),
    CONSTRAINT chk_confidence_level CHECK (
        confidence_level IS NULL OR (confidence_level > 0 AND confidence_level <= 1)
    ),
    CONSTRAINT chk_revenue_bounds CHECK (
        revenue_lower_bound IS NULL OR 
        revenue_upper_bound IS NULL OR 
        revenue_upper_bound >= revenue_lower_bound
    )
);

-- Demand forecasts: Item-level demand predictions
CREATE TABLE demand_forecasts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    menu_item_id UUID NOT NULL REFERENCES menu_items(id) ON DELETE CASCADE,
    forecast_date DATE NOT NULL,
    forecast_type VARCHAR(50) NOT NULL, -- 'daily', 'hourly'
    forecast_hour INTEGER, -- For hourly forecasts (0-23)
    
    -- Forecasted demand
    predicted_quantity INTEGER NOT NULL, -- Predicted number of items to be sold
    quantity_lower_bound INTEGER,
    quantity_upper_bound INTEGER,
    confidence_level DECIMAL(5, 2) DEFAULT 0.95,
    
    -- Model information
    model_version VARCHAR(50),
    model_type VARCHAR(50),
    features_used TEXT[],
    
    -- Timing dimensions
    day_of_week INTEGER,
    is_weekend BOOLEAN,
    is_holiday BOOLEAN DEFAULT FALSE,
    
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_forecast_type_demand CHECK (
        forecast_type IN ('daily', 'hourly')
    ),
    CONSTRAINT chk_forecast_hour_demand CHECK (
        forecast_hour IS NULL OR (forecast_hour >= 0 AND forecast_hour <= 23)
    ),
    CONSTRAINT chk_predicted_quantity CHECK (predicted_quantity >= 0),
    CONSTRAINT chk_quantity_bounds CHECK (
        quantity_lower_bound IS NULL OR 
        quantity_upper_bound IS NULL OR 
        quantity_upper_bound >= quantity_lower_bound
    ),
    CONSTRAINT chk_confidence_level_demand CHECK (
        confidence_level IS NULL OR (confidence_level > 0 AND confidence_level <= 1)
    )
);

-- Inventory recommendations: AI suggestions for inventory management
CREATE TABLE inventory_recommendations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    raw_material_id UUID NOT NULL REFERENCES raw_materials(id) ON DELETE CASCADE,
    recommendation_date DATE NOT NULL,
    
    -- Recommendations
    recommended_quantity DECIMAL(10, 3) NOT NULL, -- Recommended stock level
    current_quantity DECIMAL(10, 3), -- Current stock at time of recommendation
    reorder_quantity DECIMAL(10, 3), -- Recommended quantity to order
    urgency_level VARCHAR(50) DEFAULT 'normal', -- 'low', 'normal', 'high', 'critical'
    
    -- Reasoning
    recommendation_reason TEXT, -- Explanation for the recommendation
    expected_demand DECIMAL(10, 3), -- Expected demand for the period
    days_until_stockout INTEGER, -- Predicted days until stock runs out
    lead_time_days INTEGER, -- Supplier lead time in days
    
    -- Status
    recommendation_status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'approved', 'rejected', 'ordered'
    action_taken_at TIMESTAMP WITH TIME ZONE,
    action_notes TEXT,
    
    -- Model information
    model_version VARCHAR(50),
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_recommended_quantity CHECK (recommended_quantity >= 0),
    CONSTRAINT chk_current_quantity CHECK (current_quantity IS NULL OR current_quantity >= 0),
    CONSTRAINT chk_reorder_quantity CHECK (reorder_quantity IS NULL OR reorder_quantity >= 0),
    CONSTRAINT chk_urgency_level CHECK (
        urgency_level IN ('low', 'normal', 'high', 'critical')
    ),
    CONSTRAINT chk_recommendation_status CHECK (
        recommendation_status IN ('pending', 'approved', 'rejected', 'ordered', 'completed')
    ),
    CONSTRAINT chk_days_until_stockout CHECK (days_until_stockout IS NULL OR days_until_stockout >= 0),
    CONSTRAINT chk_lead_time CHECK (lead_time_days IS NULL OR lead_time_days >= 0)
);

-- Staff schedule recommendations: AI suggestions for optimal staffing
CREATE TABLE staff_schedule_recommendations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    recommendation_date DATE NOT NULL,
    recommendation_hour INTEGER, -- For hourly recommendations (0-23), NULL for daily
    
    -- Staffing recommendations
    recommended_staff_count INTEGER NOT NULL, -- Recommended number of staff
    recommended_roles JSONB, -- JSON object with role-specific counts, e.g., {"chef": 2, "server": 3}
    current_staff_count INTEGER, -- Current scheduled staff count
    
    -- Reasoning
    expected_order_volume INTEGER, -- Expected number of orders
    expected_revenue DECIMAL(10, 2), -- Expected revenue for the period
    recommendation_reason TEXT,
    
    -- Cost implications
    estimated_labor_cost DECIMAL(10, 2), -- Estimated labor cost for recommended staffing
    cost_vs_revenue_ratio DECIMAL(5, 2), -- Labor cost as percentage of revenue
    
    -- Status
    recommendation_status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'approved', 'rejected', 'scheduled'
    action_taken_at TIMESTAMP WITH TIME ZONE,
    action_notes TEXT,
    
    -- Model information
    model_version VARCHAR(50),
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_recommended_staff_count CHECK (recommended_staff_count >= 0),
    CONSTRAINT chk_current_staff_count CHECK (current_staff_count IS NULL OR current_staff_count >= 0),
    CONSTRAINT chk_recommendation_hour CHECK (
        recommendation_hour IS NULL OR (recommendation_hour >= 0 AND recommendation_hour <= 23)
    ),
    CONSTRAINT chk_expected_order_volume CHECK (expected_order_volume IS NULL OR expected_order_volume >= 0),
    CONSTRAINT chk_expected_revenue CHECK (expected_revenue IS NULL OR expected_revenue >= 0),
    CONSTRAINT chk_labor_cost CHECK (estimated_labor_cost IS NULL OR estimated_labor_cost >= 0),
    CONSTRAINT chk_cost_ratio CHECK (cost_vs_revenue_ratio IS NULL OR cost_vs_revenue_ratio >= 0),
    CONSTRAINT chk_recommendation_status_staff CHECK (
        recommendation_status IN ('pending', 'approved', 'rejected', 'scheduled', 'completed')
    )
);

-- Indexes for performance
CREATE INDEX idx_sales_forecasts_outlet_id ON sales_forecasts(outlet_id);
CREATE INDEX idx_sales_forecasts_date ON sales_forecasts(forecast_date);
CREATE INDEX idx_sales_forecasts_type ON sales_forecasts(forecast_type);
CREATE INDEX idx_sales_forecasts_hour ON sales_forecasts(forecast_hour) WHERE forecast_hour IS NOT NULL;
CREATE INDEX idx_sales_forecasts_generated_at ON sales_forecasts(generated_at);

CREATE INDEX idx_demand_forecasts_outlet_id ON demand_forecasts(outlet_id);
CREATE INDEX idx_demand_forecasts_menu_item_id ON demand_forecasts(menu_item_id);
CREATE INDEX idx_demand_forecasts_date ON demand_forecasts(forecast_date);
CREATE INDEX idx_demand_forecasts_type ON demand_forecasts(forecast_type);

CREATE INDEX idx_inventory_recommendations_outlet_id ON inventory_recommendations(outlet_id);
CREATE INDEX idx_inventory_recommendations_raw_material_id ON inventory_recommendations(raw_material_id);
CREATE INDEX idx_inventory_recommendations_date ON inventory_recommendations(recommendation_date);
CREATE INDEX idx_inventory_recommendations_status ON inventory_recommendations(recommendation_status);
CREATE INDEX idx_inventory_recommendations_urgency ON inventory_recommendations(urgency_level);

CREATE INDEX idx_staff_schedule_recommendations_outlet_id ON staff_schedule_recommendations(outlet_id);
CREATE INDEX idx_staff_schedule_recommendations_date ON staff_schedule_recommendations(recommendation_date);
CREATE INDEX idx_staff_schedule_recommendations_status ON staff_schedule_recommendations(recommendation_status);

-- Comments for documentation
COMMENT ON TABLE sales_forecasts IS 'AI-generated sales predictions with confidence intervals for revenue and order volume';
COMMENT ON TABLE demand_forecasts IS 'Item-level demand predictions for menu items';
COMMENT ON TABLE inventory_recommendations IS 'AI suggestions for inventory management including reorder quantities and urgency levels';
COMMENT ON TABLE staff_schedule_recommendations IS 'AI recommendations for optimal staffing levels based on predicted demand';

COMMENT ON COLUMN sales_forecasts.confidence_level IS 'Confidence level of the prediction (e.g., 0.95 for 95% confidence interval)';
COMMENT ON COLUMN sales_forecasts.features_used IS 'Array of feature names used in the ML model for this prediction';
COMMENT ON COLUMN inventory_recommendations.urgency_level IS 'Urgency of the recommendation: low, normal, high, critical';
COMMENT ON COLUMN staff_schedule_recommendations.recommended_roles IS 'JSON object with recommended staff count per role';

-- Triggers to update updated_at timestamp
CREATE TRIGGER update_sales_forecasts_updated_at
    BEFORE UPDATE ON sales_forecasts
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_demand_forecasts_updated_at
    BEFORE UPDATE ON demand_forecasts
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_inventory_recommendations_updated_at
    BEFORE UPDATE ON inventory_recommendations
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_staff_schedule_recommendations_updated_at
    BEFORE UPDATE ON staff_schedule_recommendations
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

