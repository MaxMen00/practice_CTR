-- Initial schema for cost operations analytics system

CREATE TABLE IF NOT EXISTS departments (
    id SERIAL PRIMARY KEY,
    department_code VARCHAR(64) NOT NULL UNIQUE,
    department_name VARCHAR(255) NOT NULL,
    default_hourly_rate NUMERIC(12, 2) NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    employee_id VARCHAR(64) NOT NULL UNIQUE,
    employee_name VARCHAR(255) NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(id),
    position VARCHAR(255),
    individual_hourly_rate NUMERIC(12, 2),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS cases (
    id SERIAL PRIMARY KEY,
    case_id VARCHAR(64) NOT NULL UNIQUE,
    case_type VARCHAR(255),
    started_at TIMESTAMPTZ,
    finished_at TIMESTAMPTZ,
    total_duration_minutes INTEGER,
    total_cost NUMERIC(14, 2),
    operation_count INTEGER DEFAULT 0,
    is_anomaly BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS operations (
    id SERIAL PRIMARY KEY,
    operation_id VARCHAR(64) NOT NULL UNIQUE,
    case_id INTEGER NOT NULL REFERENCES cases(id),
    operation_name VARCHAR(255) NOT NULL,
    operation_category VARCHAR(255),
    employee_id INTEGER NOT NULL REFERENCES employees(id),
    department_id INTEGER NOT NULL REFERENCES departments(id),
    timestamp_start TIMESTAMPTZ,
    timestamp_end TIMESTAMPTZ,
    duration_minutes INTEGER NOT NULL,
    status VARCHAR(64),
    hourly_rate_used NUMERIC(12, 2),
    rate_source VARCHAR(64),
    operation_cost NUMERIC(14, 2),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS calculation_runs (
    id SERIAL PRIMARY KEY,
    started_at TIMESTAMPTZ DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    status VARCHAR(32) DEFAULT 'pending',
    operations_count INTEGER,
    cases_count INTEGER,
    total_cost NUMERIC(16, 2),
    comment VARCHAR(512)
);

CREATE TABLE IF NOT EXISTS cost_anomalies (
    id SERIAL PRIMARY KEY,
    case_id INTEGER NOT NULL REFERENCES cases(id),
    anomaly_type VARCHAR(64) NOT NULL,
    anomaly_score NUMERIC(10, 4),
    actual_cost NUMERIC(14, 2),
    expected_cost NUMERIC(14, 2),
    absolute_deviation NUMERIC(14, 2),
    relative_deviation_percent NUMERIC(10, 2),
    reason VARCHAR(1024),
    detected_at TIMESTAMPTZ DEFAULT NOW()
);
