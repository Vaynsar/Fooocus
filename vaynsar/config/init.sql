-- VAYNSAR Database Schema
-- Initialize PostgreSQL database with core tables

-- Users and authentication
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Conversation history
CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    session_id VARCHAR(255) NOT NULL,
    message_type VARCHAR(50) NOT NULL, -- 'user', 'assistant', 'system'
    content TEXT NOT NULL,
    intent VARCHAR(100),
    entities JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processing_time_ms INTEGER
);

-- Mission logs (as specified in requirements)
CREATE TABLE IF NOT EXISTS mission_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    mission_type VARCHAR(100) NOT NULL,
    description TEXT,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    duration INTERVAL,
    outcome TEXT,
    lessons_learned TEXT,
    status VARCHAR(50) DEFAULT 'active' -- 'active', 'completed', 'failed', 'cancelled'
);

-- System versions and updates
CREATE TABLE IF NOT EXISTS system_versions (
    id SERIAL PRIMARY KEY,
    component VARCHAR(100) NOT NULL,
    version VARCHAR(50) NOT NULL,
    changes TEXT,
    performance_metrics JSONB,
    installed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- Contacts and relationships
CREATE TABLE IF NOT EXISTS contacts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    name VARCHAR(200) NOT NULL,
    relationship VARCHAR(100),
    phone VARCHAR(50),
    email VARCHAR(200),
    address TEXT,
    threat_level INTEGER DEFAULT 0, -- 0-10 scale
    trust_level INTEGER DEFAULT 5, -- 0-10 scale
    last_interaction TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Smart home devices
CREATE TABLE IF NOT EXISTS smart_devices (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    name VARCHAR(200) NOT NULL,
    device_type VARCHAR(100) NOT NULL, -- 'light', 'camera', 'sensor', 'lock', etc.
    location VARCHAR(200),
    ip_address INET,
    mac_address VARCHAR(17),
    manufacturer VARCHAR(100),
    model VARCHAR(100),
    firmware_version VARCHAR(50),
    is_online BOOLEAN DEFAULT false,
    last_seen TIMESTAMP,
    configuration JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Security events
CREATE TABLE IF NOT EXISTS security_events (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(100) NOT NULL, -- 'motion_detected', 'door_opened', 'alarm_triggered', etc.
    device_id INTEGER REFERENCES smart_devices(id),
    location VARCHAR(200),
    severity VARCHAR(20) DEFAULT 'low', -- 'low', 'medium', 'high', 'critical'
    description TEXT,
    metadata JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    acknowledged BOOLEAN DEFAULT false,
    acknowledged_by INTEGER REFERENCES users(id),
    acknowledged_at TIMESTAMP
);

-- Health monitoring data
CREATE TABLE IF NOT EXISTS health_metrics (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    metric_type VARCHAR(100) NOT NULL, -- 'heart_rate', 'steps', 'sleep', 'weight', etc.
    value NUMERIC,
    unit VARCHAR(20),
    source VARCHAR(100), -- 'fitbit', 'manual', 'apple_health', etc.
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

-- Financial tracking
CREATE TABLE IF NOT EXISTS financial_transactions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    transaction_type VARCHAR(50) NOT NULL, -- 'income', 'expense', 'investment'
    category VARCHAR(100),
    amount DECIMAL(12,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    description TEXT,
    account VARCHAR(100),
    date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

-- Research papers and documents
CREATE TABLE IF NOT EXISTS research_documents (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    title VARCHAR(500) NOT NULL,
    authors TEXT,
    abstract TEXT,
    url VARCHAR(1000),
    pdf_path VARCHAR(500),
    publication_date DATE,
    journal VARCHAR(200),
    doi VARCHAR(100),
    tags TEXT[],
    summary TEXT,
    relevance_score NUMERIC(3,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Task and project management
CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    title VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    priority VARCHAR(20) DEFAULT 'medium', -- 'low', 'medium', 'high', 'urgent'
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'in_progress', 'completed', 'cancelled'
    due_date TIMESTAMP,
    estimated_duration INTERVAL,
    actual_duration INTERVAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    metadata JSONB
);

-- System configuration and settings
CREATE TABLE IF NOT EXISTS system_settings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    setting_key VARCHAR(200) NOT NULL,
    setting_value TEXT,
    setting_type VARCHAR(50) DEFAULT 'string', -- 'string', 'number', 'boolean', 'json'
    description TEXT,
    is_encrypted BOOLEAN DEFAULT false,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, setting_key)
);

-- Voice training data
CREATE TABLE IF NOT EXISTS voice_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    profile_name VARCHAR(100) NOT NULL,
    voice_samples_path VARCHAR(500),
    model_path VARCHAR(500),
    accuracy_score NUMERIC(5,4),
    training_completed BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_trained TIMESTAMP
);

-- API usage and rate limiting
CREATE TABLE IF NOT EXISTS api_usage (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    endpoint VARCHAR(200) NOT NULL,
    method VARCHAR(10) NOT NULL,
    status_code INTEGER,
    response_time_ms INTEGER,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address INET,
    user_agent TEXT
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_conversations_user_session ON conversations(user_id, session_id);
CREATE INDEX IF NOT EXISTS idx_conversations_timestamp ON conversations(timestamp);
CREATE INDEX IF NOT EXISTS idx_security_events_timestamp ON security_events(timestamp);
CREATE INDEX IF NOT EXISTS idx_security_events_severity ON security_events(severity);
CREATE INDEX IF NOT EXISTS idx_health_metrics_user_type ON health_metrics(user_id, metric_type);
CREATE INDEX IF NOT EXISTS idx_tasks_user_status ON tasks(user_id, status);
CREATE INDEX IF NOT EXISTS idx_api_usage_timestamp ON api_usage(timestamp);

-- Insert default admin user (password: 'admin123' - should be changed)
INSERT INTO users (username, email, hashed_password) 
VALUES ('suryansh', 'suryansh@vaynsar.ai', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewMBdApprls.Ue7u')
ON CONFLICT (username) DO NOTHING;

-- Insert default system settings
INSERT INTO system_settings (user_id, setting_key, setting_value, setting_type, description) 
VALUES 
    (1, 'voice_wake_word', 'vaynsar', 'string', 'Wake word for voice activation'),
    (1, 'voice_confidence_threshold', '0.8', 'number', 'Minimum confidence for voice recognition'),
    (1, 'conversation_memory_days', '30', 'number', 'Days to keep conversation history'),
    (1, 'security_alert_level', 'medium', 'string', 'Default security alert sensitivity'),
    (1, 'holographic_ui_enabled', 'true', 'boolean', 'Enable holographic UI interface'),
    (1, 'ai_personality_mode', 'jarvis', 'string', 'AI personality profile')
ON CONFLICT (user_id, setting_key) DO NOTHING;