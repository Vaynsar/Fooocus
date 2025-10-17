-- VAYNSAR Database Initialization Script
-- This script creates the initial database schema for VAYNSAR

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create conversation_logs table
CREATE TABLE IF NOT EXISTS conversation_logs (
    id SERIAL PRIMARY KEY,
    message_id VARCHAR(255) UNIQUE NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    context JSONB,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create action_logs table
CREATE TABLE IF NOT EXISTS action_logs (
    id SERIAL PRIMARY KEY,
    action_id VARCHAR(255) UNIQUE NOT NULL,
    intent VARCHAR(100) NOT NULL,
    entities JSONB,
    params JSONB,
    result JSONB,
    status VARCHAR(50) NOT NULL CHECK (status IN ('executing', 'completed', 'failed', 'cancelled')),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    execution_time FLOAT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create system_versions table
CREATE TABLE IF NOT EXISTS system_versions (
    id SERIAL PRIMARY KEY,
    component VARCHAR(100) NOT NULL,
    version VARCHAR(50) NOT NULL,
    changes TEXT,
    performance_metrics JSONB,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create user_preferences table
CREATE TABLE IF NOT EXISTS user_preferences (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    preference_key VARCHAR(100) NOT NULL,
    preference_value JSONB NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, preference_key)
);

-- Create mission_logs table
CREATE TABLE IF NOT EXISTS mission_logs (
    id SERIAL PRIMARY KEY,
    mission_id VARCHAR(255) UNIQUE NOT NULL,
    mission_type VARCHAR(100) NOT NULL,
    description TEXT,
    status VARCHAR(50) NOT NULL CHECK (status IN ('active', 'completed', 'failed', 'cancelled')),
    start_time TIMESTAMP WITH TIME ZONE,
    end_time TIMESTAMP WITH TIME ZONE,
    duration INTERVAL,
    outcome TEXT,
    lessons_learned TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create contacts table
CREATE TABLE IF NOT EXISTS contacts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    relationship VARCHAR(100),
    contact_info JSONB,
    threat_level INTEGER DEFAULT 1 CHECK (threat_level BETWEEN 1 AND 5),
    last_interaction TIMESTAMP WITH TIME ZONE,
    notes TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create security_alerts table
CREATE TABLE IF NOT EXISTS security_alerts (
    id SERIAL PRIMARY KEY,
    alert_id VARCHAR(255) UNIQUE NOT NULL,
    alert_type VARCHAR(100) NOT NULL,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    message TEXT NOT NULL,
    location VARCHAR(200),
    camera_id VARCHAR(100),
    confidence FLOAT,
    acknowledged BOOLEAN DEFAULT FALSE,
    acknowledged_at TIMESTAMP WITH TIME ZONE,
    resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create smart_home_devices table
CREATE TABLE IF NOT EXISTS smart_home_devices (
    id SERIAL PRIMARY KEY,
    device_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    device_type VARCHAR(100) NOT NULL,
    location VARCHAR(200),
    status VARCHAR(50) NOT NULL,
    last_seen TIMESTAMP WITH TIME ZONE,
    properties JSONB,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create health_metrics table
CREATE TABLE IF NOT EXISTS health_metrics (
    id SERIAL PRIMARY KEY,
    metric_type VARCHAR(100) NOT NULL,
    value FLOAT NOT NULL,
    unit VARCHAR(50),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create research_papers table
CREATE TABLE IF NOT EXISTS research_papers (
    id SERIAL PRIMARY KEY,
    paper_id VARCHAR(255) UNIQUE NOT NULL,
    title TEXT NOT NULL,
    authors TEXT[],
    abstract TEXT,
    published_date DATE,
    source VARCHAR(200),
    url TEXT,
    tags TEXT[],
    saved BOOLEAN DEFAULT FALSE,
    notes TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create financial_transactions table
CREATE TABLE IF NOT EXISTS financial_transactions (
    id SERIAL PRIMARY KEY,
    transaction_id VARCHAR(255) UNIQUE NOT NULL,
    transaction_type VARCHAR(50) NOT NULL,
    amount DECIMAL(15,2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'USD',
    category VARCHAR(100),
    description TEXT,
    account VARCHAR(100),
    date DATE NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create workshop_jobs table
CREATE TABLE IF NOT EXISTS workshop_jobs (
    id SERIAL PRIMARY KEY,
    job_id VARCHAR(255) UNIQUE NOT NULL,
    job_type VARCHAR(50) NOT NULL,
    equipment_id VARCHAR(100) NOT NULL,
    file_path TEXT,
    material VARCHAR(100),
    status VARCHAR(50) NOT NULL,
    progress INTEGER DEFAULT 0 CHECK (progress BETWEEN 0 AND 100),
    start_time TIMESTAMP WITH TIME ZONE,
    end_time TIMESTAMP WITH TIME ZONE,
    estimated_duration INTEGER, -- in minutes
    actual_duration INTEGER, -- in minutes
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_conversation_timestamp ON conversation_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_conversation_role ON conversation_logs(role);
CREATE INDEX IF NOT EXISTS idx_conversation_message_id ON conversation_logs(message_id);

CREATE INDEX IF NOT EXISTS idx_action_timestamp ON action_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_action_intent ON action_logs(intent);
CREATE INDEX IF NOT EXISTS idx_action_status ON action_logs(status);

CREATE INDEX IF NOT EXISTS idx_user_preferences_user_id ON user_preferences(user_id);
CREATE INDEX IF NOT EXISTS idx_user_preferences_key ON user_preferences(preference_key);

CREATE INDEX IF NOT EXISTS idx_mission_logs_status ON mission_logs(status);
CREATE INDEX IF NOT EXISTS idx_mission_logs_type ON mission_logs(mission_type);

CREATE INDEX IF NOT EXISTS idx_security_alerts_severity ON security_alerts(severity);
CREATE INDEX IF NOT EXISTS idx_security_alerts_acknowledged ON security_alerts(acknowledged);
CREATE INDEX IF NOT EXISTS idx_security_alerts_created_at ON security_alerts(created_at);

CREATE INDEX IF NOT EXISTS idx_smart_home_devices_type ON smart_home_devices(device_type);
CREATE INDEX IF NOT EXISTS idx_smart_home_devices_status ON smart_home_devices(status);

CREATE INDEX IF NOT EXISTS idx_health_metrics_type ON health_metrics(metric_type);
CREATE INDEX IF NOT EXISTS idx_health_metrics_timestamp ON health_metrics(timestamp);

CREATE INDEX IF NOT EXISTS idx_research_papers_saved ON research_papers(saved);
CREATE INDEX IF NOT EXISTS idx_research_papers_published_date ON research_papers(published_date);

CREATE INDEX IF NOT EXISTS idx_financial_transactions_type ON financial_transactions(transaction_type);
CREATE INDEX IF NOT EXISTS idx_financial_transactions_date ON financial_transactions(date);

CREATE INDEX IF NOT EXISTS idx_workshop_jobs_type ON workshop_jobs(job_type);
CREATE INDEX IF NOT EXISTS idx_workshop_jobs_status ON workshop_jobs(status);
CREATE INDEX IF NOT EXISTS idx_workshop_jobs_equipment ON workshop_jobs(equipment_id);

-- Create full-text search indexes
CREATE INDEX IF NOT EXISTS idx_conversation_content_fts ON conversation_logs USING gin(to_tsvector('english', content));
CREATE INDEX IF NOT EXISTS idx_research_papers_title_fts ON research_papers USING gin(to_tsvector('english', title));
CREATE INDEX IF NOT EXISTS idx_research_papers_abstract_fts ON research_papers USING gin(to_tsvector('english', abstract));

-- Insert initial system data
INSERT INTO system_versions (component, version, changes, performance_metrics) VALUES
('vaynsar_core', '1.0.0', 'Initial release', '{"cpu_usage": 0, "memory_usage": 0, "uptime": 0}'),
('voice_recognition', '1.0.0', 'Whisper integration', '{"accuracy": 0.95, "latency": 200}'),
('nlp_engine', '1.0.0', 'LLaMA 3 integration', '{"model_size": "8B", "context_length": 4096}'),
('tts_engine', '1.0.0', 'Piper TTS integration', '{"voice_quality": "high", "latency": 150}'),
('smart_home', '1.0.0', 'Home Assistant integration', '{"devices_connected": 0}'),
('security', '1.0.0', 'Camera monitoring system', '{"cameras_active": 0, "alerts_count": 0}'),
('research', '1.0.0', 'ArXiv integration', '{"papers_indexed": 0}'),
('health', '1.0.0', 'Health monitoring', '{"metrics_tracked": 0}'),
('finance', '1.0.0', 'Financial management', '{"transactions_count": 0}'),
('workshop', '1.0.0', '3D printing and CNC', '{"jobs_completed": 0}');

-- Insert default user preferences
INSERT INTO user_preferences (user_id, preference_key, preference_value) VALUES
('suryansh', 'name', '"Suryansh"'),
('suryansh', 'language', '"en-US"'),
('suryansh', 'timezone', '"UTC"'),
('suryansh', 'voice_enabled', 'true'),
('suryansh', 'wake_word', '"VAYNSAR"'),
('suryansh', 'voice_volume', '0.8'),
('suryansh', 'theme', '"dark"'),
('suryansh', 'holographic_ui', 'true'),
('suryansh', 'animations', 'true'),
('suryansh', 'ai_personality', '"professional"'),
('suryansh', 'response_length', '"medium"'),
('suryansh', 'learning_enabled', 'true');

-- Insert sample contacts
INSERT INTO contacts (name, relationship, contact_info, threat_level, last_interaction, notes) VALUES
('Emergency Services', 'emergency', '{"phone": "911", "type": "emergency"}', 1, NOW(), 'Primary emergency contact'),
('Suryansh', 'self', '{"phone": "+1234567890", "email": "suryansh@example.com"}', 1, NOW(), 'Primary user'),
('Family Member', 'family', '{"phone": "+1234567891", "email": "family@example.com"}', 1, NOW() - INTERVAL '1 day', 'Family contact'),
('Colleague', 'work', '{"phone": "+1234567892", "email": "colleague@company.com"}', 2, NOW() - INTERVAL '3 days', 'Work colleague');

-- Insert sample smart home devices
INSERT INTO smart_home_devices (device_id, name, device_type, location, status, last_seen, properties) VALUES
('light_living_room', 'Living Room Light', 'light', 'Living Room', 'off', NOW(), '{"brightness": 0, "color": "white", "dimmable": true}'),
('thermostat_main', 'Main Thermostat', 'thermostat', 'Living Room', 'auto', NOW(), '{"temperature": 72, "mode": "auto", "fan": "auto"}'),
('camera_front_door', 'Front Door Camera', 'camera', 'Front Door', 'online', NOW(), '{"resolution": "1080p", "night_vision": true, "motion_detection": true}'),
('lock_front_door', 'Front Door Lock', 'lock', 'Front Door', 'locked', NOW(), '{"battery_level": 85, "auto_lock": true}'),
('speaker_living_room', 'Living Room Speaker', 'speaker', 'Living Room', 'off', NOW(), '{"volume": 0, "source": "none"}');

-- Insert sample health metrics
INSERT INTO health_metrics (metric_type, value, unit, timestamp, metadata) VALUES
('weight', 70.0, 'kg', NOW(), '{"source": "manual"}'),
('height', 175.0, 'cm', NOW(), '{"source": "manual"}'),
('heart_rate', 72, 'bpm', NOW(), '{"source": "fitness_tracker"}'),
('sleep_hours', 8.0, 'hours', NOW() - INTERVAL '1 day', '{"source": "fitness_tracker"}'),
('steps', 8500, 'steps', NOW(), '{"source": "fitness_tracker"}');

-- Insert sample research papers
INSERT INTO research_papers (paper_id, title, authors, abstract, published_date, source, url, tags, saved) VALUES
('arxiv:2301.00001', 'Advances in Artificial Intelligence', ARRAY['John Doe', 'Jane Smith'], 'This paper presents recent advances in artificial intelligence...', '2023-01-01', 'ArXiv', 'https://arxiv.org/abs/2301.00001', ARRAY['AI', 'Machine Learning'], true),
('arxiv:2301.00002', 'Quantum Computing Applications', ARRAY['Alice Johnson', 'Bob Wilson'], 'We explore applications of quantum computing in various domains...', '2023-01-02', 'ArXiv', 'https://arxiv.org/abs/2301.00002', ARRAY['Quantum Computing', 'Physics'], false);

-- Insert sample financial transactions
INSERT INTO financial_transactions (transaction_id, transaction_type, amount, currency, category, description, account, date) VALUES
('txn_001', 'expense', -50.00, 'USD', 'food', 'Grocery shopping', 'checking', CURRENT_DATE),
('txn_002', 'income', 5000.00, 'USD', 'salary', 'Monthly salary', 'checking', CURRENT_DATE - INTERVAL '1 day'),
('txn_003', 'expense', -25.00, 'USD', 'transportation', 'Gas station', 'checking', CURRENT_DATE - INTERVAL '2 days'),
('txn_004', 'investment', -1000.00, 'USD', 'stocks', 'Stock purchase', 'investment', CURRENT_DATE - INTERVAL '3 days');

-- Insert sample workshop jobs
INSERT INTO workshop_jobs (job_id, job_type, equipment_id, file_path, material, status, progress, start_time, estimated_duration) VALUES
('print_001', '3d_print', 'printer_1', '/files/bracket.stl', 'PLA', 'completed', 100, NOW() - INTERVAL '2 hours', 120),
('print_002', '3d_print', 'printer_2', '/files/case.stl', 'PETG', 'printing', 75, NOW() - INTERVAL '1 hour', 90),
('cnc_001', 'cnc', 'cnc_1', '/files/part.gcode', 'MDF', 'completed', 100, NOW() - INTERVAL '3 hours', 60);

-- Create views for common queries
CREATE OR REPLACE VIEW recent_conversations AS
SELECT 
    message_id,
    role,
    content,
    timestamp,
    context
FROM conversation_logs
WHERE timestamp >= NOW() - INTERVAL '24 hours'
ORDER BY timestamp DESC;

CREATE OR REPLACE VIEW system_health AS
SELECT 
    component,
    version,
    performance_metrics,
    timestamp
FROM system_versions
WHERE timestamp >= NOW() - INTERVAL '1 hour'
ORDER BY timestamp DESC;

CREATE OR REPLACE VIEW active_alerts AS
SELECT 
    alert_id,
    alert_type,
    severity,
    message,
    location,
    created_at
FROM security_alerts
WHERE acknowledged = FALSE AND resolved = FALSE
ORDER BY created_at DESC;

-- Create functions for common operations
CREATE OR REPLACE FUNCTION get_conversation_history(limit_count INTEGER DEFAULT 50)
RETURNS TABLE (
    message_id VARCHAR(255),
    role VARCHAR(50),
    content TEXT,
    timestamp TIMESTAMP WITH TIME ZONE
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        cl.message_id,
        cl.role,
        cl.content,
        cl.timestamp
    FROM conversation_logs cl
    ORDER BY cl.timestamp DESC
    LIMIT limit_count;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION get_system_metrics(hours_back INTEGER DEFAULT 24)
RETURNS TABLE (
    component VARCHAR(100),
    avg_cpu FLOAT,
    avg_memory FLOAT,
    uptime_hours FLOAT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        sv.component,
        AVG((sv.performance_metrics->>'cpu_usage')::FLOAT) as avg_cpu,
        AVG((sv.performance_metrics->>'memory_usage')::FLOAT) as avg_memory,
        AVG((sv.performance_metrics->>'uptime')::FLOAT) as uptime_hours
    FROM system_versions sv
    WHERE sv.timestamp >= NOW() - (hours_back || ' hours')::INTERVAL
    GROUP BY sv.component;
END;
$$ LANGUAGE plpgsql;

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO vaynsar_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO vaynsar_user;
-- GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO vaynsar_user;

-- Create a function to clean up old data
CREATE OR REPLACE FUNCTION cleanup_old_data(days_to_keep INTEGER DEFAULT 30)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER := 0;
BEGIN
    -- Clean up old conversation logs
    DELETE FROM conversation_logs 
    WHERE timestamp < NOW() - (days_to_keep || ' days')::INTERVAL;
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    -- Clean up old action logs
    DELETE FROM action_logs 
    WHERE timestamp < NOW() - (days_to_keep || ' days')::INTERVAL;
    
    -- Clean up old health metrics
    DELETE FROM health_metrics 
    WHERE timestamp < NOW() - (days_to_keep || ' days')::INTERVAL;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Create a function to get system statistics
CREATE OR REPLACE FUNCTION get_system_stats()
RETURNS TABLE (
    total_conversations BIGINT,
    total_actions BIGINT,
    total_alerts BIGINT,
    total_devices BIGINT,
    total_transactions BIGINT,
    total_papers BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        (SELECT COUNT(*) FROM conversation_logs) as total_conversations,
        (SELECT COUNT(*) FROM action_logs) as total_actions,
        (SELECT COUNT(*) FROM security_alerts) as total_alerts,
        (SELECT COUNT(*) FROM smart_home_devices) as total_devices,
        (SELECT COUNT(*) FROM financial_transactions) as total_transactions,
        (SELECT COUNT(*) FROM research_papers) as total_papers;
END;
$$ LANGUAGE plpgsql;

-- Insert initial conversation
INSERT INTO conversation_logs (message_id, role, content, context) VALUES
('welcome_001', 'system', 'VAYNSAR system initialized successfully', '{"type": "system_startup"}'),
('welcome_002', 'assistant', 'Hello Suryansh, I am VAYNSAR, your AI assistant. How can I help you today?', '{"type": "greeting", "personality": "professional"}');

COMMIT;