import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { 
  Activity, 
  Cpu, 
  HardDrive, 
  Wifi, 
  Shield, 
  Camera,
  Home,
  Brain,
  Zap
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

const StatusBadge = styled.div`
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 16px;
  background: rgba(0, 255, 255, 0.1);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 20px;
  backdrop-filter: blur(10px);
  
  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: ${props => props.connected ? props.theme.colors.success : props.theme.colors.error};
    animation: ${props => props.connected ? 'pulse' : 'none'} 2s infinite;
  }
  
  .status-text {
    font-family: ${props => props.theme.fonts.primary};
    font-size: 0.9rem;
    color: ${props => props.theme.colors.text};
  }
  
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }
`;

const Grid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
`;

const Card = styled(motion.div)`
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

const Metric = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  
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
  height: 8px;
  background: rgba(0, 255, 255, 0.2);
  border-radius: 4px;
  overflow: hidden;
  margin-top: 10px;
  
  .progress {
    height: 100%;
    background: linear-gradient(90deg, ${props => props.theme.colors.primary}, ${props => props.theme.colors.secondary});
    border-radius: 4px;
    transition: width 0.3s ease;
  }
`;

const SystemLogs = styled.div`
  background: rgba(0, 0, 0, 0.5);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 12px;
  padding: 20px;
  height: 300px;
  overflow-y: auto;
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

const Dashboard = ({ isConnected, lastMessage }) => {
  const [systemMetrics, setSystemMetrics] = useState({
    cpu: 45,
    memory: 65,
    disk: 30,
    network: 85
  });
  
  const [logs, setLogs] = useState([
    { timestamp: '12:34:56', level: 'info', message: 'VAYNSAR system initialized' },
    { timestamp: '12:35:12', level: 'info', message: 'Voice recognition activated' },
    { timestamp: '12:35:45', level: 'warning', message: 'High CPU usage detected' },
    { timestamp: '12:36:01', level: 'info', message: 'Smart home devices connected' },
    { timestamp: '12:36:23', level: 'error', message: 'Camera 2 connection lost' },
  ]);
  
  useEffect(() => {
    // Simulate real-time updates
    const interval = setInterval(() => {
      setSystemMetrics(prev => ({
        cpu: Math.max(0, Math.min(100, prev.cpu + (Math.random() - 0.5) * 10)),
        memory: Math.max(0, Math.min(100, prev.memory + (Math.random() - 0.5) * 5)),
        disk: Math.max(0, Math.min(100, prev.disk + (Math.random() - 0.5) * 2)),
        network: Math.max(0, Math.min(100, prev.network + (Math.random() - 0.5) * 15))
      }));
    }, 2000);
    
    return () => clearInterval(interval);
  }, []);
  
  useEffect(() => {
    if (lastMessage) {
      const newLog = {
        timestamp: new Date().toLocaleTimeString(),
        level: 'info',
        message: `Received: ${lastMessage.type}`
      };
      setLogs(prev => [newLog, ...prev.slice(0, 49)]);
    }
  }, [lastMessage]);
  
  return (
    <Container>
      <Header>
        <Title>VAYNSAR Dashboard</Title>
        <StatusBadge connected={isConnected}>
          <div className="status-dot"></div>
          <div className="status-text">
            {isConnected ? 'System Online' : 'Connecting...'}
          </div>
        </StatusBadge>
      </Header>
      
      <Grid>
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <CardHeader>
            <Cpu className="icon" size={24} />
            <div className="title">System Performance</div>
          </CardHeader>
          <Metric>
            <span className="label">CPU Usage</span>
            <span className="value">{systemMetrics.cpu.toFixed(1)}%</span>
          </Metric>
          <ProgressBar>
            <div className="progress" style={{ width: `${systemMetrics.cpu}%` }}></div>
          </ProgressBar>
          <Metric>
            <span className="label">Memory Usage</span>
            <span className="value">{systemMetrics.memory.toFixed(1)}%</span>
          </Metric>
          <ProgressBar>
            <div className="progress" style={{ width: `${systemMetrics.memory}%` }}></div>
          </ProgressBar>
        </Card>
        
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <CardHeader>
            <HardDrive className="icon" size={24} />
            <div className="title">Storage</div>
          </CardHeader>
          <Metric>
            <span className="label">Disk Usage</span>
            <span className="value">{systemMetrics.disk.toFixed(1)}%</span>
          </Metric>
          <ProgressBar>
            <div className="progress" style={{ width: `${systemMetrics.disk}%` }}></div>
          </ProgressBar>
          <Metric>
            <span className="label">Available Space</span>
            <span className="value">2.8 TB</span>
          </Metric>
        </Card>
        
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <CardHeader>
            <Wifi className="icon" size={24} />
            <div className="title">Network</div>
          </CardHeader>
          <Metric>
            <span className="label">Bandwidth</span>
            <span className="value">{systemMetrics.network.toFixed(1)}%</span>
          </Metric>
          <ProgressBar>
            <div className="progress" style={{ width: `${systemMetrics.network}%` }}></div>
          </ProgressBar>
          <Metric>
            <span className="label">Speed</span>
            <span className="value">125 Mbps</span>
          </Metric>
        </Card>
        
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <CardHeader>
            <Shield className="icon" size={24} />
            <div className="title">Security Status</div>
          </CardHeader>
          <Metric>
            <span className="label">Threat Level</span>
            <span className="value" style={{ color: '#00ff00' }}>Low</span>
          </Metric>
          <Metric>
            <span className="label">Active Cameras</span>
            <span className="value">3/3</span>
          </Metric>
          <Metric>
            <span className="label">Last Alert</span>
            <span className="value">2 hours ago</span>
          </Metric>
        </Card>
        
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <CardHeader>
            <Home className="icon" size={24} />
            <div className="title">Smart Home</div>
          </CardHeader>
          <Metric>
            <span className="label">Connected Devices</span>
            <span className="value">12</span>
          </Metric>
          <Metric>
            <span className="label">Active Scenes</span>
            <span className="value">3</span>
          </Metric>
          <Metric>
            <span className="label">Energy Usage</span>
            <span className="value">2.4 kW</span>
          </Metric>
        </Card>
        
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
        >
          <CardHeader>
            <Brain className="icon" size={24} />
            <div className="title">AI Status</div>
          </CardHeader>
          <Metric>
            <span className="label">Model Status</span>
            <span className="value" style={{ color: '#00ff00' }}>Active</span>
          </Metric>
          <Metric>
            <span className="label">Processing Power</span>
            <span className="value">85%</span>
          </Metric>
          <Metric>
            <span className="label">Memory Usage</span>
            <span className="value">8.2 GB</span>
          </Metric>
        </Card>
      </Grid>
      
      <SystemLogs>
        <CardHeader>
          <Activity className="icon" size={24} />
          <div className="title">System Logs</div>
        </CardHeader>
        {logs.map((log, index) => (
          <LogEntry key={index}>
            <span className="timestamp">{log.timestamp}</span>
            <span className={`level ${log.level}`}>{log.level.toUpperCase()}</span>
            <span className="message">{log.message}</span>
          </LogEntry>
        ))}
      </SystemLogs>
    </Container>
  );
};

export default Dashboard;