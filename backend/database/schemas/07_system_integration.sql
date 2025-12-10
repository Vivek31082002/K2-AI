-- ============================================================================
-- K2 AI QSR Platform - System Integration Schema
-- ============================================================================
-- This file contains tables for user authentication, POS integration logs,
-- alerts, and audit logs for system tracking and monitoring
-- ============================================================================

-- Users table: System users for authentication and authorization
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    outlet_id UUID REFERENCES outlets(id) ON DELETE SET NULL, -- NULL for org-level users
    
    -- Authentication
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL, -- Hashed password
    username VARCHAR(100) UNIQUE,
    
    -- User information
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    
    -- Role and permissions
    role VARCHAR(50) NOT NULL, -- 'super_admin', 'org_admin', 'outlet_manager', 'staff', 'viewer'
    permissions JSONB, -- JSON object with specific permissions
    
    -- Account status
    is_active BOOLEAN DEFAULT TRUE,
    is_email_verified BOOLEAN DEFAULT FALSE,
    last_login_at TIMESTAMP WITH TIME ZONE,
    password_changed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Security
    failed_login_attempts INTEGER DEFAULT 0,
    locked_until TIMESTAMP WITH TIME ZONE, -- Account lockout expiry
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_role CHECK (
        role IN ('super_admin', 'org_admin', 'outlet_manager', 'staff', 'viewer', 'analyst')
    ),
    CONSTRAINT chk_failed_attempts CHECK (failed_login_attempts >= 0),
    CONSTRAINT chk_user_org_outlet CHECK (
        (organization_id IS NOT NULL) OR (outlet_id IS NOT NULL)
    )
);

-- POS integration logs: Track synchronization with POS systems
CREATE TABLE pos_integration_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    
    -- Integration details
    integration_type VARCHAR(50) NOT NULL, -- 'order_sync', 'menu_sync', 'inventory_sync', 'payment_sync'
    pos_system VARCHAR(50) NOT NULL, -- 'petpooja', 'posist', 'eatos', etc.
    
    -- Request/Response
    request_payload JSONB, -- Request data sent to POS
    response_payload JSONB, -- Response received from POS
    request_url TEXT, -- API endpoint called
    
    -- Status
    status VARCHAR(50) NOT NULL, -- 'success', 'failed', 'partial', 'pending'
    status_code INTEGER, -- HTTP status code
    error_message TEXT, -- Error details if failed
    
    -- Timing
    started_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    duration_ms INTEGER, -- Duration in milliseconds
    
    -- Records processed
    records_synced INTEGER DEFAULT 0, -- Number of records successfully synced
    records_failed INTEGER DEFAULT 0, -- Number of records that failed
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_integration_type CHECK (
        integration_type IN ('order_sync', 'menu_sync', 'inventory_sync', 'payment_sync', 'customer_sync', 'other')
    ),
    CONSTRAINT chk_status CHECK (
        status IN ('success', 'failed', 'partial', 'pending', 'timeout', 'cancelled')
    ),
    CONSTRAINT chk_status_code CHECK (status_code IS NULL OR (status_code >= 100 AND status_code < 600)),
    CONSTRAINT chk_duration CHECK (duration_ms IS NULL OR duration_ms >= 0),
    CONSTRAINT chk_records_synced CHECK (records_synced >= 0),
    CONSTRAINT chk_records_failed CHECK (records_failed >= 0)
);

-- Alerts: System notifications and alerts
CREATE TABLE alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    outlet_id UUID REFERENCES outlets(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL, -- Alert recipient (NULL for broadcast)
    
    -- Alert details
    alert_type VARCHAR(50) NOT NULL, -- 'inventory_low', 'sales_anomaly', 'staff_shortage', 'system_error', 'forecast_ready', etc.
    severity VARCHAR(50) NOT NULL DEFAULT 'info', -- 'info', 'warning', 'error', 'critical'
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    
    -- Related entities
    related_entity_type VARCHAR(50), -- 'order', 'inventory', 'staff', 'forecast', etc.
    related_entity_id UUID, -- ID of the related entity
    
    -- Status
    status VARCHAR(50) DEFAULT 'unread', -- 'unread', 'read', 'acknowledged', 'resolved', 'dismissed'
    acknowledged_at TIMESTAMP WITH TIME ZONE,
    acknowledged_by UUID REFERENCES users(id) ON DELETE SET NULL,
    resolved_at TIMESTAMP WITH TIME ZONE,
    resolved_by UUID REFERENCES users(id) ON DELETE SET NULL,
    
    -- Metadata
    metadata JSONB, -- Additional alert data
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_alert_type CHECK (
        alert_type IN (
            'inventory_low', 'inventory_critical', 'sales_anomaly', 'sales_spike', 'sales_drop',
            'staff_shortage', 'forecast_ready', 'system_error', 'pos_sync_failed',
            'order_issue', 'payment_failed', 'weather_alert', 'holiday_reminder', 'other'
        )
    ),
    CONSTRAINT chk_severity CHECK (
        severity IN ('info', 'warning', 'error', 'critical')
    ),
    CONSTRAINT chk_alert_status CHECK (
        status IN ('unread', 'read', 'acknowledged', 'resolved', 'dismissed')
    ),
    CONSTRAINT chk_alert_org_outlet CHECK (
        (organization_id IS NOT NULL) OR (outlet_id IS NOT NULL)
    )
);

-- Audit logs: Track all important system changes and actions
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Actor information
    user_id UUID REFERENCES users(id) ON DELETE SET NULL, -- User who performed the action
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    outlet_id UUID REFERENCES outlets(id) ON DELETE CASCADE,
    
    -- Action details
    action_type VARCHAR(50) NOT NULL, -- 'create', 'update', 'delete', 'login', 'logout', 'export', etc.
    entity_type VARCHAR(50) NOT NULL, -- 'order', 'menu_item', 'inventory', 'staff', 'user', etc.
    entity_id UUID, -- ID of the affected entity
    
    -- Changes
    old_values JSONB, -- Previous values (for updates/deletes)
    new_values JSONB, -- New values (for creates/updates)
    changes JSONB, -- Diff of what changed
    
    -- Request context
    ip_address INET, -- IP address of the request
    user_agent TEXT, -- User agent string
    request_id VARCHAR(100), -- Request ID for tracing
    
    -- Additional information
    description TEXT, -- Human-readable description
    metadata JSONB, -- Additional context
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_action_type CHECK (
        action_type IN ('create', 'update', 'delete', 'login', 'logout', 'export', 'import', 'sync', 'approve', 'reject', 'other')
    )
);

-- Indexes for performance
CREATE INDEX idx_users_organization_id ON users(organization_id);
CREATE INDEX idx_users_outlet_id ON users(outlet_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username) WHERE username IS NOT NULL;
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_is_active ON users(is_active);

CREATE INDEX idx_pos_integration_logs_outlet_id ON pos_integration_logs(outlet_id);
CREATE INDEX idx_pos_integration_logs_type ON pos_integration_logs(integration_type);
CREATE INDEX idx_pos_integration_logs_status ON pos_integration_logs(status);
CREATE INDEX idx_pos_integration_logs_started_at ON pos_integration_logs(started_at);
CREATE INDEX idx_pos_integration_logs_pos_system ON pos_integration_logs(pos_system);

CREATE INDEX idx_alerts_organization_id ON alerts(organization_id);
CREATE INDEX idx_alerts_outlet_id ON alerts(outlet_id);
CREATE INDEX idx_alerts_user_id ON alerts(user_id) WHERE user_id IS NOT NULL;
CREATE INDEX idx_alerts_type ON alerts(alert_type);
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_alerts_status ON alerts(status);
CREATE INDEX idx_alerts_created_at ON alerts(created_at);
CREATE INDEX idx_alerts_entity ON alerts(related_entity_type, related_entity_id) WHERE related_entity_id IS NOT NULL;

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id) WHERE user_id IS NOT NULL;
CREATE INDEX idx_audit_logs_organization_id ON audit_logs(organization_id) WHERE organization_id IS NOT NULL;
CREATE INDEX idx_audit_logs_outlet_id ON audit_logs(outlet_id) WHERE outlet_id IS NOT NULL;
CREATE INDEX idx_audit_logs_action_type ON audit_logs(action_type);
CREATE INDEX idx_audit_logs_entity_type ON audit_logs(entity_type);
CREATE INDEX idx_audit_logs_entity_id ON audit_logs(entity_id) WHERE entity_id IS NOT NULL;
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id) WHERE entity_id IS NOT NULL;

-- Comments for documentation
COMMENT ON TABLE users IS 'System users with authentication and authorization information';
COMMENT ON TABLE pos_integration_logs IS 'Logs of all POS system integration sync operations';
COMMENT ON TABLE alerts IS 'System alerts and notifications for various events and conditions';
COMMENT ON TABLE audit_logs IS 'Comprehensive audit trail of all system changes and user actions';

COMMENT ON COLUMN users.permissions IS 'JSON object with specific permissions for fine-grained access control';
COMMENT ON COLUMN users.locked_until IS 'Timestamp until which account is locked due to failed login attempts';
COMMENT ON COLUMN pos_integration_logs.request_payload IS 'JSON payload of the request sent to POS system';
COMMENT ON COLUMN pos_integration_logs.response_payload IS 'JSON payload of the response received from POS system';
COMMENT ON COLUMN alerts.metadata IS 'Additional alert data in JSON format';
COMMENT ON COLUMN audit_logs.changes IS 'JSON diff showing what fields changed in the entity';

-- Triggers to update updated_at timestamp
CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_alerts_updated_at
    BEFORE UPDATE ON alerts
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

