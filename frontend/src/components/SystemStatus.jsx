import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { 
  Server, 
  Database, 
  Cpu, 
  HardDrive, 
  Wifi, 
  Shield,
  CheckCircle,
  XCircle,
  AlertTriangle,
  RefreshCw
} from 'lucide-react';

const Container = styled.div`
  width: 100vw;
  height: 100vh;
  background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
  padding: 20px;
  overflow-y: auto;
`;

const Header = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
`;

const Title = styled.h1`
  font-family: ${props => props.theme.fonts.primary};
  font-size: 2.5rem;
  color: ${props => props.theme.colors.primary};
  text-shadow: ${props => props.theme.effects.glow};
  margin: 0;
`;

const RefreshButton = styled(motion.button)`
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: rgba(0, 255, 255, 0.1);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 25px;
  color: ${props => props.theme.colors.primary};
  cursor: pointer;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
  
  &:hover {
    background: ${props => props.theme.colors.primary}30;
    box-shadow: ${props => props.theme.effects.glow};
  }
  
  svg {
    width: 20px;
    height: 20px;
  }
`;

const StatusGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
`;

const StatusCard = styled(motion.div)`
  background: rgba(0, 255, 255, 0.05);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 12px;
  padding: 20px;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
  
  &:hover {
    background: rgba(0, 255, 255, 0.1);
    box-shadow: ${props => props.theme.effects.glow};
  }
`;

const CardHeader = styled.div`
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 15px;
  
  .icon {
    color: ${props => props.theme.colors.primary};
  }
  
  .title {
    font-family: ${props => props.theme.fonts.primary};
    font-size: 1.2rem;
    color: ${props => props.theme.colors.text};
  }
`;

const StatusIndicator = styled.div`
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 15px;
  
  .status-icon {
    color: ${props => {
      switch (props.status) {
        case 'online': return props.theme.colors.success;
        case 'warning': return props.theme.colors.warning;
        case 'error': return props.theme.colors.error;
        default: return props.theme.colors.textSecondary;
      }
    }};
  }
  
  .status-text {
    font-family: ${props => props.theme.fonts.primary};
    font-size: 1rem;
    color: ${props => props.theme.colors.text};
  }
`;

const Metric = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  
  .label {
    color: ${props => props.theme.colors.textSecondary};
    font-size: 0.9rem;
  }
  
  .value {
    color: ${props => props.theme.colors.text};
    font-family: ${props => props.theme.fonts.primary};
    font-weight: 700;
  }
`;

const ProgressBar = styled.div`
  width: 100%;
  height: 6px;
  background: rgba(0, 255, 255, 0.2);
  border-radius: 3px;
  overflow: hidden;
  margin-top: 8px;
  
  .progress {
    height: 100%;
    background: linear-gradient(90deg, ${props => props.theme.colors.primary}, ${props => props.theme.colors.secondary});
    border-radius: 3px;
    transition: width 0.3s ease;
  }
`;

const LogsSection = styled.div`
  background: rgba(0, 0, 0, 0.5);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 12px;
  padding: 20px;
  margin-top: 30px;
`;

const LogsHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
`;

const LogsTitle = styled.h3`
  font-family: ${props => props.theme.fonts.primary};
  font-size: 1.5rem;
  color: ${props => props.theme.colors.primary};
  margin: 0;
`;

const LogEntry = styled.div`
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
  font-family: ${props => props.theme.fonts.secondary};
  font-size: 0.9rem;
  
  .timestamp {
    color: ${props => props.theme.colors.textSecondary};
    min-width: 80px;
  }
  
  .level {
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 0.7rem;
    font-weight: 700;
    min-width: 50px;
    text-align: center;
    
    &.info {
      background: rgba(0, 255, 255, 0.2);
      color: ${props => props.theme.colors.primary};
    }
    
    &.warning {
      background: rgba(255, 255, 0, 0.2);
      color: ${props => props.theme.colors.warning};
    }
    
    &.error {
      background: rgba(255, 0, 0, 0.2);
      color: ${props => props.theme.colors.error};
    }
  }
  
  .message {
    color: ${props => props.theme.colors.text};
    flex: 1;
  }
`;

const SystemStatus = ({ isConnected }) => {
  const [systemData, setSystemData] = useState({
    backend: { status: 'online', uptime: '2d 14h 32m', version: '1.0.0' },
    database: { status: 'online', connections: 12, size: '2.1GB' },
    ai: { status: 'online', model: 'LLaMA 3', memory: '8.2GB' },
    voice: { status: 'online', engine: 'Whisper', language: 'en-US' },
    security: { status: 'warning', cameras: 3, alerts: 1 },
    smartHome: { status: 'online', devices: 12, scenes: 3 }
  });
  
  const [logs, setLogs] = useState([
    { timestamp: '12:34:56', level: 'info', message: 'System initialized successfully' },
    { timestamp: '12:35:12', level: 'info', message: 'Database connection established' },
    { timestamp: '12:35:45', level: 'warning', message: 'High memory usage detected' },
    { timestamp: '12:36:01', level: 'info', message: 'AI model loaded successfully' },
    { timestamp: '12:36:23', level: 'error', message: 'Camera 2 connection lost' },
    { timestamp: '12:36:45', level: 'info', message: 'Voice recognition activated' },
    { timestamp: '12:37:12', level: 'info', message: 'Smart home devices synchronized' },
    { timestamp: '12:37:34', level: 'warning', message: 'Security alert: Motion detected' },
  ]);
  
  const [isRefreshing, setIsRefreshing] = useState(false);
  
  const handleRefresh = async () => {
    setIsRefreshing(true);
    
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // Update system data
    setSystemData(prev => ({
      ...prev,
      backend: { ...prev.backend, uptime: '2d 14h 33m' }
    }));
    
    // Add new log entry
    const newLog = {
      timestamp: new Date().toLocaleTimeString(),
      level: 'info',
      message: 'System status refreshed'
    };
    setLogs(prev => [newLog, ...prev.slice(0, 49)]);
    
    setIsRefreshing(false);
  };
  
  const getStatusIcon = (status) => {
    switch (status) {
      case 'online': return <CheckCircle size={20} />;
      case 'warning': return <AlertTriangle size={20} />;
      case 'error': return <XCircle size={20} />;
      default: return <XCircle size={20} />;
    }
  };
  
  const getStatusColor = (status) => {
    switch (status) {
      case 'online': return '#00ff00';
      case 'warning': return '#ffff00';
      case 'error': return '#ff0000';
      default: return '#666666';
    }
  };
  
  return (
    <Container>
      <Header>
        <Title>System Status</Title>
        <RefreshButton
          onClick={handleRefresh}
          disabled={isRefreshing}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <RefreshCw className={isRefreshing ? 'animate-spin' : ''} />
          Refresh
        </RefreshButton>
      </Header>
      
      <StatusGrid>
        <StatusCard
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <CardHeader>
            <Server className="icon" size={24} />
            <div className="title">Backend Services</div>
          </CardHeader>
          <StatusIndicator status={systemData.backend.status}>
            <div className="status-icon">
              {getStatusIcon(systemData.backend.status)}
            </div>
            <div className="status-text">
              {systemData.backend.status.toUpperCase()}
            </div>
          </StatusIndicator>
          <Metric>
            <span className="label">Uptime</span>
            <span className="value">{systemData.backend.uptime}</span>
          </Metric>
          <Metric>
            <span className="label">Version</span>
            <span className="value">{systemData.backend.version}</span>
          </Metric>
        </StatusCard>
        
        <StatusCard
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <CardHeader>
            <Database className="icon" size={24} />
            <div className="title">Database</div>
          </CardHeader>
          <StatusIndicator status={systemData.database.status}>
            <div className="status-icon">
              {getStatusIcon(systemData.database.status)}
            </div>
            <div className="status-text">
              {systemData.database.status.toUpperCase()}
            </div>
          </StatusIndicator>
          <Metric>
            <span className="label">Connections</span>
            <span className="value">{systemData.database.connections}</span>
          </Metric>
          <Metric>
            <span className="label">Size</span>
            <span className="value">{systemData.database.size}</span>
          </Metric>
        </StatusCard>
        
        <StatusCard
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <CardHeader>
            <Cpu className="icon" size={24} />
            <div className="title">AI Engine</div>
          </CardHeader>
          <StatusIndicator status={systemData.ai.status}>
            <div className="status-icon">
              {getStatusIcon(systemData.ai.status)}
            </div>
            <div className="status-text">
              {systemData.ai.status.toUpperCase()}
            </div>
          </StatusIndicator>
          <Metric>
            <span className="label">Model</span>
            <span className="value">{systemData.ai.model}</span>
          </Metric>
          <Metric>
            <span className="label">Memory</span>
            <span className="value">{systemData.ai.memory}</span>
          </Metric>
        </StatusCard>
        
        <StatusCard
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <CardHeader>
            <Wifi className="icon" size={24} />
            <div className="title">Voice Recognition</div>
          </CardHeader>
          <StatusIndicator status={systemData.voice.status}>
            <div className="status-icon">
              {getStatusIcon(systemData.voice.status)}
            </div>
            <div className="status-text">
              {systemData.voice.status.toUpperCase()}
            </div>
          </StatusIndicator>
          <Metric>
            <span className="label">Engine</span>
            <span className="value">{systemData.voice.engine}</span>
          </Metric>
          <Metric>
            <span className="label">Language</span>
            <span className="value">{systemData.voice.language}</span>
          </Metric>
        </StatusCard>
        
        <StatusCard
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <CardHeader>
            <Shield className="icon" size={24} />
            <div className="title">Security System</div>
          </CardHeader>
          <StatusIndicator status={systemData.security.status}>
            <div className="status-icon">
              {getStatusIcon(systemData.security.status)}
            </div>
            <div className="status-text">
              {systemData.security.status.toUpperCase()}
            </div>
          </StatusIndicator>
          <Metric>
            <span className="label">Cameras</span>
            <span className="value">{systemData.security.cameras}/3</span>
          </Metric>
          <Metric>
            <span className="label">Alerts</span>
            <span className="value">{systemData.security.alerts}</span>
          </Metric>
        </StatusCard>
        
        <StatusCard
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
        >
          <CardHeader>
            <HardDrive className="icon" size={24} />
            <div className="title">Smart Home</div>
          </CardHeader>
          <StatusIndicator status={systemData.smartHome.status}>
            <div className="status-icon">
              {getStatusIcon(systemData.smartHome.status)}
            </div>
            <div className="status-text">
              {systemData.smartHome.status.toUpperCase()}
            </div>
          </StatusIndicator>
          <Metric>
            <span className="label">Devices</span>
            <span className="value">{systemData.smartHome.devices}</span>
          </Metric>
          <Metric>
            <span className="label">Scenes</span>
            <span className="value">{systemData.smartHome.scenes}</span>
          </Metric>
        </StatusCard>
      </StatusGrid>
      
      <LogsSection>
        <LogsHeader>
          <LogsTitle>System Logs</LogsTitle>
        </LogsHeader>
        {logs.map((log, index) => (
          <LogEntry key={index}>
            <span className="timestamp">{log.timestamp}</span>
            <span className={`level ${log.level}`}>{log.level.toUpperCase()}</span>
            <span className="message">{log.message}</span>
          </LogEntry>
        ))}
      </LogsSection>
    </Container>
  );
};

export default SystemStatus;