-- ============================================================================
-- K2 AI QSR Platform - Staff and Scheduling Schema
-- ============================================================================
-- This file contains tables for staff management, shift scheduling,
-- and attendance tracking
-- ============================================================================

-- Staff table: Employee information
CREATE TABLE staff (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    employee_code VARCHAR(50) NOT NULL, -- Unique employee code (e.g., 'EMP001')
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(20),
    role VARCHAR(50) NOT NULL, -- 'manager', 'chef', 'server', 'cashier', 'delivery', 'other'
    employment_type VARCHAR(50) NOT NULL, -- 'full_time', 'part_time', 'contract', 'temporary'
    hire_date DATE NOT NULL,
    termination_date DATE,
    hourly_rate DECIMAL(10, 2), -- Hourly wage
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_role CHECK (
        role IN ('manager', 'chef', 'server', 'cashier', 'delivery', 'kitchen_staff', 'other')
    ),
    CONSTRAINT chk_employment_type CHECK (
        employment_type IN ('full_time', 'part_time', 'contract', 'temporary', 'intern')
    ),
    CONSTRAINT chk_termination_date CHECK (
        termination_date IS NULL OR termination_date >= hire_date
    ),
    CONSTRAINT chk_hourly_rate CHECK (hourly_rate IS NULL OR hourly_rate >= 0),
    CONSTRAINT uq_outlet_employee_code UNIQUE (outlet_id, employee_code)
);

-- Staff shifts: Scheduled and actual shift times
CREATE TABLE staff_shifts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    staff_id UUID NOT NULL REFERENCES staff(id) ON DELETE CASCADE,
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    shift_date DATE NOT NULL,
    
    -- Scheduled times
    scheduled_start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    scheduled_end_time TIMESTAMP WITH TIME ZONE NOT NULL,
    scheduled_hours DECIMAL(5, 2), -- Calculated scheduled hours
    
    -- Actual times
    actual_start_time TIMESTAMP WITH TIME ZONE,
    actual_end_time TIMESTAMP WITH TIME ZONE,
    actual_hours DECIMAL(5, 2), -- Calculated actual hours worked
    
    -- Shift details
    shift_type VARCHAR(50), -- 'morning', 'afternoon', 'evening', 'night', 'split'
    break_duration_minutes INTEGER DEFAULT 0, -- Break time in minutes
    overtime_hours DECIMAL(5, 2) DEFAULT 0, -- Overtime hours worked
    
    -- Status
    shift_status VARCHAR(50) DEFAULT 'scheduled', -- 'scheduled', 'in_progress', 'completed', 'cancelled', 'no_show'
    notes TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_scheduled_times CHECK (scheduled_end_time > scheduled_start_time),
    CONSTRAINT chk_actual_times CHECK (
        actual_end_time IS NULL OR 
        actual_start_time IS NULL OR 
        actual_end_time > actual_start_time
    ),
    CONSTRAINT chk_scheduled_hours CHECK (scheduled_hours IS NULL OR scheduled_hours > 0),
    CONSTRAINT chk_actual_hours CHECK (actual_hours IS NULL OR actual_hours >= 0),
    CONSTRAINT chk_break_duration CHECK (break_duration_minutes >= 0),
    CONSTRAINT chk_overtime_hours CHECK (overtime_hours >= 0),
    CONSTRAINT chk_shift_status CHECK (
        shift_status IN ('scheduled', 'in_progress', 'completed', 'cancelled', 'no_show', 'absent')
    ),
    CONSTRAINT chk_shift_type CHECK (
        shift_type IS NULL OR shift_type IN ('morning', 'afternoon', 'evening', 'night', 'split', 'other')
    )
);

-- Staff attendance: Daily attendance records
CREATE TABLE staff_attendance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    staff_id UUID NOT NULL REFERENCES staff(id) ON DELETE CASCADE,
    outlet_id UUID NOT NULL REFERENCES outlets(id) ON DELETE CASCADE,
    attendance_date DATE NOT NULL,
    
    -- Clock in/out times
    clock_in_time TIMESTAMP WITH TIME ZONE,
    clock_out_time TIMESTAMP WITH TIME ZONE,
    
    -- Attendance status
    attendance_status VARCHAR(50) NOT NULL, -- 'present', 'absent', 'late', 'half_day', 'leave'
    leave_type VARCHAR(50), -- 'sick', 'casual', 'paid', 'unpaid', 'holiday' (if on leave)
    
    -- Calculated fields
    hours_worked DECIMAL(5, 2) DEFAULT 0,
    late_minutes INTEGER DEFAULT 0, -- Minutes late if late arrival
    early_departure_minutes INTEGER DEFAULT 0, -- Minutes early if left early
    
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_clock_times CHECK (
        clock_out_time IS NULL OR 
        clock_in_time IS NULL OR 
        clock_out_time > clock_in_time
    ),
    CONSTRAINT chk_attendance_status CHECK (
        attendance_status IN ('present', 'absent', 'late', 'half_day', 'leave', 'holiday')
    ),
    CONSTRAINT chk_leave_type CHECK (
        leave_type IS NULL OR leave_type IN ('sick', 'casual', 'paid', 'unpaid', 'holiday', 'other')
    ),
    CONSTRAINT chk_hours_worked CHECK (hours_worked >= 0),
    CONSTRAINT chk_late_minutes CHECK (late_minutes >= 0),
    CONSTRAINT chk_early_departure CHECK (early_departure_minutes >= 0),
    CONSTRAINT uq_staff_date UNIQUE (staff_id, attendance_date)
);

-- Indexes for performance
CREATE INDEX idx_staff_outlet_id ON staff(outlet_id);
CREATE INDEX idx_staff_employee_code ON staff(employee_code);
CREATE INDEX idx_staff_role ON staff(role);
CREATE INDEX idx_staff_is_active ON staff(is_active);
CREATE INDEX idx_staff_employment_type ON staff(employment_type);

CREATE INDEX idx_staff_shifts_staff_id ON staff_shifts(staff_id);
CREATE INDEX idx_staff_shifts_outlet_id ON staff_shifts(outlet_id);
CREATE INDEX idx_staff_shifts_shift_date ON staff_shifts(shift_date);
CREATE INDEX idx_staff_shifts_scheduled_start ON staff_shifts(scheduled_start_time);
CREATE INDEX idx_staff_shifts_status ON staff_shifts(shift_status);

CREATE INDEX idx_staff_attendance_staff_id ON staff_attendance(staff_id);
CREATE INDEX idx_staff_attendance_outlet_id ON staff_attendance(outlet_id);
CREATE INDEX idx_staff_attendance_date ON staff_attendance(attendance_date);
CREATE INDEX idx_staff_attendance_status ON staff_attendance(attendance_status);

-- Comments for documentation
COMMENT ON TABLE staff IS 'Employee information including roles, employment type, and compensation';
COMMENT ON TABLE staff_shifts IS 'Scheduled and actual shift times for staff members';
COMMENT ON TABLE staff_attendance IS 'Daily attendance records with clock in/out times and status';

COMMENT ON COLUMN staff.role IS 'Employee role: manager, chef, server, cashier, delivery, etc.';
COMMENT ON COLUMN staff_shifts.scheduled_hours IS 'Calculated scheduled hours for the shift';
COMMENT ON COLUMN staff_shifts.actual_hours IS 'Calculated actual hours worked (may differ from scheduled)';
COMMENT ON COLUMN staff_attendance.attendance_status IS 'Daily attendance status: present, absent, late, half_day, leave';

-- Triggers to update updated_at timestamp
CREATE TRIGGER update_staff_updated_at
    BEFORE UPDATE ON staff
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_staff_shifts_updated_at
    BEFORE UPDATE ON staff_shifts
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_staff_attendance_updated_at
    BEFORE UPDATE ON staff_attendance
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

