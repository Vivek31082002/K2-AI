-- ============================================================================
-- K2 AI QSR Platform - Sales and Orders Schema
-- ============================================================================
-- This file contains tables for orders, order items, and pre-aggregated
-- sales summaries with comprehensive timing dimensions for forecasting
-- ============================================================================

-- Orders table: Customer orders with comprehensive timing breakdown
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    order_number VARCHAR(100) NOT NULL, -- Unique order number (e.g., 'ORD-2024-001')
    pos_order_id VARCHAR(100), -- Order ID from POS system
    order_type VARCHAR(50) NOT NULL, -- 'dine_in', 'takeaway', 'delivery', 'online'
    order_status VARCHAR(50) NOT NULL DEFAULT 'pending', -- 'pending', 'confirmed', 'preparing', 'ready', 'completed', 'cancelled'
    
    -- Customer information
    customer_name VARCHAR(255),
    customer_phone VARCHAR(20),
    customer_email VARCHAR(255),
    delivery_address TEXT, -- For delivery orders
    
    -- Pricing
    subtotal DECIMAL(10, 2) NOT NULL DEFAULT 0,
    tax_amount DECIMAL(10, 2) DEFAULT 0,
    discount_amount DECIMAL(10, 2) DEFAULT 0,
    delivery_charge DECIMAL(10, 2) DEFAULT 0,
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0,
    
    -- Payment information
    payment_method VARCHAR(50), -- 'cash', 'card', 'upi', 'online', 'wallet'
    payment_status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'paid', 'failed', 'refunded'
    
    -- Comprehensive timing dimensions for forecasting
    order_timestamp TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    hour_of_day INTEGER NOT NULL, -- 0-23 (extracted from order_timestamp)
    day_of_week INTEGER NOT NULL, -- 0=Sunday, 1=Monday, ..., 6=Saturday
    day_of_month INTEGER NOT NULL, -- 1-31
    week_of_year INTEGER NOT NULL, -- 1-53
    month_of_year INTEGER NOT NULL, -- 1-12
    quarter INTEGER NOT NULL, -- 1-4
    year INTEGER NOT NULL,
    is_weekend BOOLEAN NOT NULL, -- TRUE if Saturday or Sunday
    is_holiday BOOLEAN DEFAULT FALSE, -- TRUE if order date is a holiday
    is_peak_hour BOOLEAN DEFAULT FALSE, -- TRUE if order is during peak hours
    
    -- Additional timing fields
    preparation_time_minutes INTEGER, -- Actual time taken to prepare
    delivery_time_minutes INTEGER, -- For delivery orders
    completed_at TIMESTAMP WITH TIME ZONE,
    cancelled_at TIMESTAMP WITH TIME ZONE,
    
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_order_type CHECK (
        order_type IN ('dine_in', 'takeaway', 'delivery', 'online', 'drive_through')
    ),
    CONSTRAINT chk_order_status CHECK (
        order_status IN ('pending', 'confirmed', 'preparing', 'ready', 'completed', 'cancelled')
    ),
    CONSTRAINT chk_payment_method CHECK (
        payment_method IS NULL OR payment_method IN ('cash', 'card', 'upi', 'online', 'wallet', 'other')
    ),
    CONSTRAINT chk_payment_status CHECK (
        payment_status IN ('pending', 'paid', 'failed', 'refunded', 'partial')
    ),
    CONSTRAINT chk_hour_of_day CHECK (hour_of_day >= 0 AND hour_of_day <= 23),
    CONSTRAINT chk_day_of_week CHECK (day_of_week >= 0 AND day_of_week <= 6),
    CONSTRAINT chk_day_of_month CHECK (day_of_month >= 1 AND day_of_month <= 31),
    CONSTRAINT chk_week_of_year CHECK (week_of_year >= 1 AND week_of_year <= 53),
    CONSTRAINT chk_month_of_year CHECK (month_of_year >= 1 AND month_of_year <= 12),
    CONSTRAINT chk_quarter CHECK (quarter >= 1 AND quarter <= 4),
    CONSTRAINT chk_subtotal CHECK (subtotal >= 0),
    CONSTRAINT chk_tax_amount CHECK (tax_amount >= 0),
    CONSTRAINT chk_discount_amount CHECK (discount_amount >= 0),
    CONSTRAINT chk_delivery_charge CHECK (delivery_charge >= 0),
    CONSTRAINT chk_total_amount CHECK (total_amount >= 0),
    CONSTRAINT chk_preparation_time CHECK (preparation_time_minutes IS NULL OR preparation_time_minutes >= 0),
    CONSTRAINT chk_delivery_time CHECK (delivery_time_minutes IS NULL OR delivery_time_minutes >= 0),
    CONSTRAINT uq_outlet_order_number UNIQUE (outlet_id, order_number)
);

-- Order items: Line items within an order
CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    menu_item_id UUID NOT NULL REFERENCES menu_items(id) ON DELETE RESTRICT,
    menu_item_variant_id UUID REFERENCES menu_item_variants(id) ON DELETE SET NULL,
    item_name VARCHAR(255) NOT NULL, -- Snapshot of item name at time of order
    variant_name VARCHAR(255), -- Snapshot of variant name
    quantity INTEGER NOT NULL DEFAULT 1,
    unit_price DECIMAL(10, 2) NOT NULL, -- Price per unit at time of order
    discount_amount DECIMAL(10, 2) DEFAULT 0,
    line_total DECIMAL(10, 2) NOT NULL, -- (unit_price * quantity) - discount_amount
    cost_per_unit DECIMAL(10, 2), -- Cost at time of order (for profit calculation)
    line_cost DECIMAL(10, 2), -- Total cost for this line item
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_quantity CHECK (quantity > 0),
    CONSTRAINT chk_unit_price CHECK (unit_price >= 0),
    CONSTRAINT chk_discount_amount CHECK (discount_amount >= 0),
    CONSTRAINT chk_line_total CHECK (line_total >= 0),
    CONSTRAINT chk_cost_per_unit CHECK (cost_per_unit IS NULL OR cost_per_unit >= 0),
    CONSTRAINT chk_line_cost CHECK (line_cost IS NULL OR line_cost >= 0)
);

-- Daily sales summary: Pre-aggregated daily sales data for faster analytics
CREATE TABLE daily_sales_summary (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    summary_date DATE NOT NULL,
    
    -- Aggregated metrics
    total_orders INTEGER NOT NULL DEFAULT 0,
    total_revenue DECIMAL(10, 2) NOT NULL DEFAULT 0,
    total_cost DECIMAL(10, 2) DEFAULT 0,
    total_profit DECIMAL(10, 2) DEFAULT 0, -- revenue - cost
    total_items_sold INTEGER NOT NULL DEFAULT 0,
    average_order_value DECIMAL(10, 2) DEFAULT 0,
    
    -- Order type breakdown
    dine_in_orders INTEGER DEFAULT 0,
    takeaway_orders INTEGER DEFAULT 0,
    delivery_orders INTEGER DEFAULT 0,
    online_orders INTEGER DEFAULT 0,
    
    -- Timing dimensions
    day_of_week INTEGER NOT NULL,
    week_of_year INTEGER NOT NULL,
    month_of_year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    year INTEGER NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    is_holiday BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_total_orders CHECK (total_orders >= 0),
    CONSTRAINT chk_total_revenue CHECK (total_revenue >= 0),
    CONSTRAINT chk_total_cost CHECK (total_cost IS NULL OR total_cost >= 0),
    CONSTRAINT chk_total_items_sold CHECK (total_items_sold >= 0),
    CONSTRAINT chk_day_of_week CHECK (day_of_week >= 0 AND day_of_week <= 6),
    CONSTRAINT uq_outlet_date UNIQUE (outlet_id, summary_date)
);

-- Hourly sales summary: Pre-aggregated hourly sales data for ML models
CREATE TABLE hourly_sales_summary (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    summary_datetime TIMESTAMP WITH TIME ZONE NOT NULL, -- Rounded to hour
    summary_date DATE NOT NULL,
    hour_of_day INTEGER NOT NULL, -- 0-23
    
    -- Aggregated metrics
    total_orders INTEGER NOT NULL DEFAULT 0,
    total_revenue DECIMAL(10, 2) NOT NULL DEFAULT 0,
    total_cost DECIMAL(10, 2) DEFAULT 0,
    total_profit DECIMAL(10, 2) DEFAULT 0,
    total_items_sold INTEGER NOT NULL DEFAULT 0,
    average_order_value DECIMAL(10, 2) DEFAULT 0,
    
    -- Timing dimensions
    day_of_week INTEGER NOT NULL,
    week_of_year INTEGER NOT NULL,
    month_of_year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    year INTEGER NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    is_holiday BOOLEAN DEFAULT FALSE,
    is_peak_hour BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_hour_of_day CHECK (hour_of_day >= 0 AND hour_of_day <= 23),
    CONSTRAINT chk_total_orders CHECK (total_orders >= 0),
    CONSTRAINT chk_total_revenue CHECK (total_revenue >= 0),
    CONSTRAINT chk_total_cost CHECK (total_cost IS NULL OR total_cost >= 0),
    CONSTRAINT chk_total_items_sold CHECK (total_items_sold >= 0),
    CONSTRAINT chk_day_of_week CHECK (day_of_week >= 0 AND day_of_week <= 6),
    CONSTRAINT uq_outlet_datetime UNIQUE (outlet_id, summary_datetime)
);

-- Indexes for performance
CREATE INDEX idx_orders_outlet_id ON orders(outlet_id);
CREATE INDEX idx_orders_order_timestamp ON orders(order_timestamp);
CREATE INDEX idx_orders_hour_of_day ON orders(hour_of_day);
CREATE INDEX idx_orders_day_of_week ON orders(day_of_week);
-- Note: Date-based queries can use order_timestamp index or the year/month index below
CREATE INDEX idx_orders_year_month ON orders(year, month_of_year);
CREATE INDEX idx_orders_is_weekend ON orders(is_weekend);
CREATE INDEX idx_orders_is_holiday ON orders(is_holiday);
CREATE INDEX idx_orders_order_status ON orders(order_status);
CREATE INDEX idx_orders_order_type ON orders(order_type);
CREATE INDEX idx_orders_payment_status ON orders(payment_status);
CREATE INDEX idx_orders_pos_order_id ON orders(pos_order_id);

CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_menu_item_id ON order_items(menu_item_id);

CREATE INDEX idx_daily_sales_summary_outlet_id ON daily_sales_summary(outlet_id);
CREATE INDEX idx_daily_sales_summary_date ON daily_sales_summary(summary_date);
CREATE INDEX idx_daily_sales_summary_year_month ON daily_sales_summary(year, month_of_year);
CREATE INDEX idx_daily_sales_summary_day_of_week ON daily_sales_summary(day_of_week);

CREATE INDEX idx_hourly_sales_summary_outlet_id ON hourly_sales_summary(outlet_id);
CREATE INDEX idx_hourly_sales_summary_datetime ON hourly_sales_summary(summary_datetime);
CREATE INDEX idx_hourly_sales_summary_date_hour ON hourly_sales_summary(summary_date, hour_of_day);
CREATE INDEX idx_hourly_sales_summary_day_of_week ON hourly_sales_summary(day_of_week);

-- Comments for documentation
COMMENT ON TABLE orders IS 'Customer orders with comprehensive timing dimensions for forecasting and analytics';
COMMENT ON TABLE order_items IS 'Line items within orders with pricing and cost information';
COMMENT ON TABLE daily_sales_summary IS 'Pre-aggregated daily sales data for faster analytics and reporting';
COMMENT ON TABLE hourly_sales_summary IS 'Pre-aggregated hourly sales data optimized for ML forecasting models';

COMMENT ON COLUMN orders.hour_of_day IS 'Hour of day (0-23) extracted from order_timestamp for time-based analysis';
COMMENT ON COLUMN orders.is_weekend IS 'TRUE if order is placed on Saturday or Sunday';
COMMENT ON COLUMN orders.is_holiday IS 'TRUE if order date is a holiday (links to holidays_events table)';
COMMENT ON COLUMN orders.is_peak_hour IS 'TRUE if order is during peak business hours';

-- Triggers to update updated_at timestamp
CREATE TRIGGER update_orders_updated_at
    BEFORE UPDATE ON orders
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_daily_sales_summary_updated_at
    BEFORE UPDATE ON daily_sales_summary
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_hourly_sales_summary_updated_at
    BEFORE UPDATE ON hourly_sales_summary
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

