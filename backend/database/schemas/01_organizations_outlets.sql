-- ============================================================================
-- K2 AI QSR Platform - Organizations and Outlets Schema
-- ============================================================================
-- This file contains tables for franchise brands (organizations) and
-- individual store locations (outlets) with their operating hours
-- ============================================================================

-- Organizations table: Represents franchise brands or parent companies
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    gstin VARCHAR(15) UNIQUE, -- GST Identification Number (15 characters)
    subscription_tier VARCHAR(50), -- e.g., 'basic', 'premium', 'enterprise'
    subscription_start_date TIMESTAMP WITH TIME ZONE,
    subscription_end_date TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT TRUE,
    contact_email VARCHAR(255),
    contact_phone VARCHAR(20),
    address TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_subscription_dates CHECK (
        subscription_end_date IS NULL OR 
        subscription_start_date IS NULL OR 
        subscription_end_date >= subscription_start_date
    )
);

-- Outlets table: Individual store locations
CREATE TABLE outlets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    outlet_code VARCHAR(50) NOT NULL, -- Unique code for the outlet (e.g., 'OUT001')
    name VARCHAR(255) NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    address TEXT,
    latitude DECIMAL(10, 8), -- GPS coordinates
    longitude DECIMAL(11, 8),
    pos_system VARCHAR(50), -- e.g., 'petpooja', 'posist', 'eatos'
    pos_api_key VARCHAR(255), -- Encrypted API key for POS integration
    pos_store_id VARCHAR(100), -- Store ID in the POS system
    operational_status VARCHAR(50) DEFAULT 'active', -- 'active', 'inactive', 'maintenance'
    opening_date DATE,
    closing_date DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_outlet_dates CHECK (
        closing_date IS NULL OR 
        opening_date IS NULL OR 
        closing_date >= opening_date
    ),
    CONSTRAINT chk_latitude CHECK (latitude IS NULL OR (latitude >= -90 AND latitude <= 90)),
    CONSTRAINT chk_longitude CHECK (longitude IS NULL OR (longitude >= -180 AND longitude <= 180)),
    CONSTRAINT chk_operational_status CHECK (
        operational_status IN ('active', 'inactive', 'maintenance', 'closed')
    )
);

-- Outlet operating hours: Daily operating hours for each outlet
CREATE TABLE outlet_operating_hours (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    day_of_week INTEGER NOT NULL, -- 0 = Sunday, 1 = Monday, ..., 6 = Saturday
    open_time TIME NOT NULL, -- Opening time (e.g., '09:00:00')
    close_time TIME NOT NULL, -- Closing time (e.g., '22:00:00')
    is_closed BOOLEAN DEFAULT FALSE, -- If true, outlet is closed on this day
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_day_of_week CHECK (day_of_week >= 0 AND day_of_week <= 6),
    CONSTRAINT chk_time_order CHECK (close_time > open_time OR is_closed = TRUE),
    CONSTRAINT uq_outlet_day UNIQUE (outlet_id, day_of_week)
);

-- Indexes for performance
CREATE INDEX idx_outlets_organization_id ON outlets(organization_id);
CREATE INDEX idx_outlets_city ON outlets(city);
CREATE INDEX idx_outlets_state ON outlets(state);
CREATE INDEX idx_outlets_pos_system ON outlets(pos_system);
CREATE INDEX idx_outlets_operational_status ON outlets(operational_status);
CREATE INDEX idx_outlets_location ON outlets(latitude, longitude); -- For geospatial queries
CREATE INDEX idx_outlet_operating_hours_outlet_id ON outlet_operating_hours(outlet_id);
CREATE INDEX idx_outlet_operating_hours_day ON outlet_operating_hours(day_of_week);

-- Comments for documentation
COMMENT ON TABLE organizations IS 'Franchise brands or parent companies that own multiple outlets';
COMMENT ON TABLE outlets IS 'Individual store locations with POS integration and location data';
COMMENT ON TABLE outlet_operating_hours IS 'Daily operating hours for each outlet by day of week';

COMMENT ON COLUMN outlets.outlet_code IS 'Unique identifier code for the outlet within the organization';
COMMENT ON COLUMN outlets.pos_system IS 'Type of POS system integrated (petpooja, posist, eatos, etc.)';
COMMENT ON COLUMN outlets.latitude IS 'GPS latitude coordinate (-90 to 90)';
COMMENT ON COLUMN outlets.longitude IS 'GPS longitude coordinate (-180 to 180)';
COMMENT ON COLUMN outlet_operating_hours.day_of_week IS 'Day of week: 0=Sunday, 1=Monday, ..., 6=Saturday';

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_organizations_updated_at
    BEFORE UPDATE ON organizations
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_outlets_updated_at
    BEFORE UPDATE ON outlets
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_outlet_operating_hours_updated_at
    BEFORE UPDATE ON outlet_operating_hours
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

