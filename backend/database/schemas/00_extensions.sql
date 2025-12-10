-- ============================================================================
-- K2 AI QSR Platform - Database Extensions
-- ============================================================================
-- This file enables required PostgreSQL extensions for the platform
-- ============================================================================

-- Enable UUID generation extension
-- Required for generating UUID primary keys across all tables
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable trigram similarity extension
-- Used for fuzzy text matching in search functionality
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Set timezone to UTC for consistent timestamp handling
SET timezone = 'UTC';

-- Add comment for documentation
COMMENT ON EXTENSION "uuid-ossp" IS 'Provides functions to generate universally unique identifiers (UUIDs)';
COMMENT ON EXTENSION "pg_trgm" IS 'Provides functions and operators for determining the similarity of text based on trigram matching';

