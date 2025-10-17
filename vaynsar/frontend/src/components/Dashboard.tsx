import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Shield, 
  Heart, 
  Wrench, 
  DollarSign, 
  Brain, 
  Home,
  Activity,
  Settings,
  Mic,
  MicOff
} from 'lucide-react';

import { useWebSocket } from '../hooks/useWebSocket';

const DashboardContainer = styled.div`
  width: 100%;
  height: 100vh;
  padding: 20px;
  display: grid;
  grid-template-columns: 1fr 300px;
  grid-template-rows: auto 1fr auto;
  gap: 20px;
  background: transparent;
`;

const Header = styled.div`
  grid-column: 1 / -1;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: ${props => props.theme.colors.surface};
  backdrop-filter: blur(10px);
  border: 1px solid ${props => props.theme.colors.glassBorder};
  border-radius: ${props => props.theme.sizes.borderRadius};
`;

const Title = styled.h1`
  font-size: 2rem;
  font-weight: 300;
  color: ${props => props.theme.colors.primary};
  text-shadow: ${props => props.theme.shadows.glow};
`;

const Subtitle = styled.p`
  color: ${props => props.theme.colors.textSecondary};
  font-size: 1rem;
`;

const MainContent = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  overflow-y: auto;
  padding-right: 10px;
`;

const Sidebar = styled.div`
  display: flex;
  flex-direction: column;
  gap: 20px;
`;

const ModuleCard = styled(motion.div)<{ accent?: string }>`
  background: ${props => props.theme.colors.surface};
  backdrop-filter: blur(10px);
  border: 1px solid ${props => props.accent || props.theme.colors.glassBorder};
  border-radius: ${props => props.theme.sizes.borderRadius};
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  
  &:hover {
    border-color: ${props => props.theme.colors.primary};
    box-shadow: ${props => props.theme.shadows.glow};
    transform: translateY(-2px);
  }
`;

const ModuleHeader = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
`;

const ModuleIcon = styled.div<{ color?: string }>`
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: ${props => props.color || props.theme.colors.primary};
  display: flex;
  align-items: center;
  justify-content: center;
  color: #000;
`;

const ModuleTitle = styled.h3`
  color: ${props => props.theme.colors.text};
  font-size: 1.2rem;
  font-weight: 500;
`;

const ModuleStatus = styled.div<{ status: 'online' | 'offline' | 'warning' }>`
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: ${props => {
    switch (props.status) {
      case 'online': return props.theme.colors.success;
      case 'warning': return props.theme.colors.warning;
      case 'offline': return props.theme.colors.error;
      default: return props.theme.colors.textSecondary;
    }
  }};
  margin-left: auto;
`;

const ModuleContent = styled.div`
  color: ${props => props.theme.colors.textSecondary};
  font-size: 0.9rem;
  line-height: 1.4;
`;

const MetricRow = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 8px 0;
`;

const MetricLabel = styled.span`
  color: ${props => props.theme.colors.textSecondary};
`;

const MetricValue = styled.span`
  color: ${props => props.theme.colors.primary};
  font-weight: 500;
`;

const QuickActions = styled.div`
  display: flex;
  gap: 10px;
  margin-top: 16px;
`;

const ActionButton = styled.button`
  background: ${props => props.theme.colors.primary};
  color: #000;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
  font-weight: 500;
  transition: all 0.2s ease;
  
  &:hover {
    background: ${props => props.theme.colors.secondary};
    transform: translateY(-1px);
  }
`;

const VoiceStatus = styled.div<{ isListening: boolean }>`
  display: flex;
  align-items: center;
  gap: 8px;
  color: ${props => props.isListening ? props.theme.colors.success : props.theme.colors.textSecondary};
`;

interface DashboardProps {
  onViewChange: (view: string) => void;
}

const Dashboard: React.FC<DashboardProps> = ({ onViewChange }) => {
  const { isConnected, lastMessage } = useWebSocket();
  const [isListening, setIsListening] = useState(false);
  const [systemMetrics, setSystemMetrics] = useState({
    cpu: 25,
    memory: 60,
    network: 'Connected',
    uptime: '2h 15m'
  });

  const modules = [
    {
      id: 'security',
      title: 'Security System',
      icon: Shield,
      status: 'online' as const,
      color: '#ff6b6b',
      metrics: {
        'Cameras Online': '3/3',
        'Sensors Active': '8/8',
        'Threat Level': 'Low',
        'Last Event': '2h ago'
      },
      actions: ['View Cameras', 'Arm System']
    },
    {
      id: 'health',
      title: 'Health Monitor',
      icon: Heart,
      status: 'online' as const,
      color: '#4ecdc4',
      metrics: {
        'Daily Steps': '8,542',
        'Heart Rate': '72 bpm',
        'Sleep Score': '85%',
        'Hydration': '6/8 glasses'
      },
      actions: ['Log Metric', 'View Trends']
    },
    {
      id: 'workshop',
      title: 'Workshop Control',
      icon: Wrench,
      status: 'warning' as const,
      color: '#45b7d1',
      metrics: {
        'Equipment Online': '4/5',
        'Active Projects': '2',
        'Robots Status': 'Idle',
        'Maintenance Due': 'CNC Mill'
      },
      actions: ['Start Print', 'Check Status']
    },
    {
      id: 'finance',
      title: 'Financial Tracker',
      icon: DollarSign,
      status: 'online' as const,
      color: '#96ceb4',
      metrics: {
        'Net Worth': '$75,420',
        'Monthly Budget': '68% used',
        'Investments': '+2.3%',
        'Bills Due': '3 pending'
      },
      actions: ['Add Expense', 'View Budget']
    }
  ];

  useEffect(() => {
    // Simulate real-time updates
    const interval = setInterval(() => {
      setSystemMetrics(prev => ({
        ...prev,
        cpu: Math.max(15, Math.min(85, prev.cpu + (Math.random() - 0.5) * 10)),
        memory: Math.max(40, Math.min(90, prev.memory + (Math.random() - 0.5) * 5))
      }));
    }, 3000);

    return () => clearInterval(interval);
  }, []);

  const handleModuleClick = (moduleId: string) => {
    onViewChange(moduleId);
  };

  return (
    <DashboardContainer>
      <Header>
        <div>
          <Title>VAYNSAR Command Center</Title>
          <Subtitle>Advanced AI Assistant - All Systems Operational</Subtitle>
        </div>
        <VoiceStatus isListening={isListening}>
          {isListening ? <Mic size={20} /> : <MicOff size={20} />}
          {isListening ? 'Listening...' : 'Voice Standby'}
        </VoiceStatus>
      </Header>

      <MainContent>
        <AnimatePresence>
          {modules.map((module) => (
            <ModuleCard
              key={module.id}
              accent={module.color}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
              onClick={() => handleModuleClick(module.id)}
            >
              <ModuleHeader>
                <ModuleIcon color={module.color}>
                  <module.icon size={20} />
                </ModuleIcon>
                <ModuleTitle>{module.title}</ModuleTitle>
                <ModuleStatus status={module.status} />
              </ModuleHeader>
              
              <ModuleContent>
                {Object.entries(module.metrics).map(([label, value]) => (
                  <MetricRow key={label}>
                    <MetricLabel>{label}:</MetricLabel>
                    <MetricValue>{value}</MetricValue>
                  </MetricRow>
                ))}
              </ModuleContent>

              <QuickActions>
                {module.actions.map((action) => (
                  <ActionButton key={action}>
                    {action}
                  </ActionButton>
                ))}
              </QuickActions>
            </ModuleCard>
          ))}
        </AnimatePresence>
      </MainContent>

      <Sidebar>
        {/* System Status Card */}
        <ModuleCard>
          <ModuleHeader>
            <ModuleIcon>
              <Activity size={20} />
            </ModuleIcon>
            <ModuleTitle>System Status</ModuleTitle>
            <ModuleStatus status="online" />
          </ModuleHeader>
          
          <ModuleContent>
            <MetricRow>
              <MetricLabel>CPU Usage:</MetricLabel>
              <MetricValue>{systemMetrics.cpu}%</MetricValue>
            </MetricRow>
            <MetricRow>
              <MetricLabel>Memory:</MetricLabel>
              <MetricValue>{systemMetrics.memory}%</MetricValue>
            </MetricRow>
            <MetricRow>
              <MetricLabel>Network:</MetricLabel>
              <MetricValue>{systemMetrics.network}</MetricValue>
            </MetricRow>
            <MetricRow>
              <MetricLabel>Uptime:</MetricLabel>
              <MetricValue>{systemMetrics.uptime}</MetricValue>
            </MetricRow>
          </ModuleContent>
        </ModuleCard>

        {/* AI Status Card */}
        <ModuleCard>
          <ModuleHeader>
            <ModuleIcon>
              <Brain size={20} />
            </ModuleIcon>
            <ModuleTitle>AI Core</ModuleTitle>
            <ModuleStatus status="online" />
          </ModuleHeader>
          
          <ModuleContent>
            <MetricRow>
              <MetricLabel>Model:</MetricLabel>
              <MetricValue>LLaMA 3</MetricValue>
            </MetricRow>
            <MetricRow>
              <MetricLabel>Confidence:</MetricLabel>
              <MetricValue>94%</MetricValue>
            </MetricRow>
            <MetricRow>
              <MetricLabel>Response Time:</MetricLabel>
              <MetricValue>0.3s</MetricValue>
            </MetricRow>
            <MetricRow>
              <MetricLabel>WebSocket:</MetricLabel>
              <MetricValue>{isConnected ? 'Connected' : 'Disconnected'}</MetricValue>
            </MetricRow>
          </ModuleContent>
        </ModuleCard>

        {/* Quick Settings */}
        <ModuleCard onClick={() => onViewChange('settings')}>
          <ModuleHeader>
            <ModuleIcon>
              <Settings size={20} />
            </ModuleIcon>
            <ModuleTitle>Settings</ModuleTitle>
          </ModuleHeader>
          
          <ModuleContent>
            Configure VAYNSAR preferences, voice settings, and system parameters.
          </ModuleContent>
        </ModuleCard>
      </Sidebar>
    </DashboardContainer>
  );
};

export default Dashboard;