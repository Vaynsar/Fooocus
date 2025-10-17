-- VAYNSAR Database Initialization Script
-- PostgreSQL Schema for VAYNSAR AI Assistant

-- Create conversations table
CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    intent VARCHAR(50),
    entities JSONB,
    emotion VARCHAR(20),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_conversations_session ON conversations(session_id, timestamp);
CREATE INDEX idx_conversations_timestamp ON conversations(timestamp DESC);

-- Create mission logs table
CREATE TABLE IF NOT EXISTS mission_logs (
    id SERIAL PRIMARY KEY,
    mission_type VARCHAR(100) NOT NULL,
    duration INTERVAL,
    outcome TEXT,
    lessons_learned TEXT,
    metadata JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_mission_logs_type ON mission_logs(mission_type);
CREATE INDEX idx_mission_logs_timestamp ON mission_logs(timestamp DESC);

-- Create system metrics table
CREATE TABLE IF NOT EXISTS system_metrics (
    id SERIAL PRIMARY KEY,
    metric_type VARCHAR(50) NOT NULL,
    value FLOAT NOT NULL,
    unit VARCHAR(20),
    metadata JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_system_metrics_type_time ON system_metrics(metric_type, timestamp);

-- Create security events table
CREATE TABLE IF NOT EXISTS security_events (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    threat_level INTEGER,
    description TEXT,
    location VARCHAR(100),
    metadata JSONB,
    resolved BOOLEAN DEFAULT FALSE,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_security_events_type ON security_events(event_type);
CREATE INDEX idx_security_events_unresolved ON security_events(resolved, timestamp) WHERE resolved = FALSE;

-- Create automation history table
CREATE TABLE IF NOT EXISTS automation_history (
    id SERIAL PRIMARY KEY,
    device_id VARCHAR(100),
    action VARCHAR(50),
    parameters JSONB,
    success BOOLEAN,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_automation_history_device ON automation_history(device_id, timestamp);

-- Create user preferences table
CREATE TABLE IF NOT EXISTS user_preferences (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    preference_key VARCHAR(100) NOT NULL,
    preference_value JSONB,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, preference_key)
);

-- Create health records table
CREATE TABLE IF NOT EXISTS health_records (
    id SERIAL PRIMARY KEY,
    record_type VARCHAR(50) NOT NULL,
    value FLOAT,
    unit VARCHAR(20),
    notes TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_health_records_type_time ON health_records(record_type, timestamp);

-- Create financial transactions table
CREATE TABLE IF NOT EXISTS financial_transactions (
    id SERIAL PRIMARY KEY,
    transaction_type VARCHAR(50) NOT NULL,
    amount DECIMAL(12, 2),
    category VARCHAR(100),
    description TEXT,
    metadata JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_financial_transactions_type ON financial_transactions(transaction_type);
CREATE INDEX idx_financial_transactions_time ON financial_transactions(timestamp DESC);

-- Create workshop jobs table
CREATE TABLE IF NOT EXISTS workshop_jobs (
    id SERIAL PRIMARY KEY,
    job_type VARCHAR(50) NOT NULL,
    machine_id VARCHAR(100),
    status VARCHAR(50),
    parameters JSONB,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_workshop_jobs_machine ON workshop_jobs(machine_id, timestamp);
CREATE INDEX idx_workshop_jobs_status ON workshop_jobs(status);

-- Create system logs table
CREATE TABLE IF NOT EXISTS system_logs (
    id SERIAL PRIMARY KEY,
    log_level VARCHAR(20) NOT NULL,
    module VARCHAR(100),
    message TEXT NOT NULL,
    metadata JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_system_logs_level_time ON system_logs(log_level, timestamp);
CREATE INDEX idx_system_logs_module ON system_logs(module);

-- Insert initial data
INSERT INTO user_preferences (user_id, preference_key, preference_value) VALUES
('suryansh', 'voice_language', '"en-GB"'),
('suryansh', 'temperature_unit', '"celsius"'),
('suryansh', 'time_format', '"24h"'),
('suryansh', 'theme', '"holographic"')
ON CONFLICT (user_id, preference_key) DO NOTHING;

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO suryansh;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO suryansh;

-- Log initialization
INSERT INTO system_logs (log_level, module, message) VALUES
('INFO', 'database', 'VAYNSAR database initialized successfully');
