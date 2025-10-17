import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { 
  ArrowLeft, 
  Shield, 
  Camera, 
  AlertTriangle, 
  Lock, 
  Unlock,
  Eye,
  Activity
} from 'lucide-react';

const PanelContainer = styled.div`
  width: 100%;
  height: 100vh;
  padding: 20px;
  background: transparent;
`;

const Header = styled.div`
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
  padding: 20px;
  background: ${props => props.theme.colors.surface};
  backdrop-filter: blur(10px);
  border: 1px solid ${props => props.theme.colors.glassBorder};
  border-radius: ${props => props.theme.sizes.borderRadius};
`;

const BackButton = styled.button`
  background: none;
  border: 1px solid ${props => props.theme.colors.glassBorder};
  color: ${props => props.theme.colors.text};
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
  
  &:hover {
    border-color: ${props => props.theme.colors.primary};
    background: rgba(0, 255, 255, 0.1);
  }
`;

const Title = styled.h1`
  font-size: 1.8rem;
  font-weight: 300;
  color: ${props => props.theme.colors.primary};
  margin: 0;
`;

const Content = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  height: calc(100vh - 140px);
`;

const Card = styled(motion.div)`
  background: ${props => props.theme.colors.surface};
  backdrop-filter: blur(10px);
  border: 1px solid ${props => props.theme.colors.glassBorder};
  border-radius: ${props => props.theme.sizes.borderRadius};
  padding: 20px;
  overflow: hidden;
`;

const CardHeader = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid ${props => props.theme.colors.glassBorder};
`;

const CardIcon = styled.div<{ color?: string }>`
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: ${props => props.color || props.theme.colors.primary};
  display: flex;
  align-items: center;
  justify-content: center;
  color: #000;
`;

const CardTitle = styled.h2`
  color: ${props => props.theme.colors.text};
  font-size: 1.3rem;
  font-weight: 500;
  margin: 0;
`;

const ThreatLevel = styled.div<{ level: 'low' | 'medium' | 'high' | 'critical' }>`
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 500;
  margin-left: auto;
  background: ${props => {
    switch (props.level) {
      case 'low': return props.theme.colors.success;
      case 'medium': return props.theme.colors.warning;
      case 'high': return '#ff6b6b';
      case 'critical': return props.theme.colors.error;
      default: return props.theme.colors.textSecondary;
    }
  }};
  color: #000;
`;

const MetricGrid = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
`;

const MetricCard = styled.div`
  padding: 16px;
  background: rgba(0, 255, 255, 0.05);
  border: 1px solid rgba(0, 255, 255, 0.2);
  border-radius: 8px;
`;

const MetricLabel = styled.div`
  font-size: 0.8rem;
  color: ${props => props.theme.colors.textSecondary};
  margin-bottom: 4px;
`;

const MetricValue = styled.div`
  font-size: 1.2rem;
  font-weight: 600;
  color: ${props => props.theme.colors.primary};
`;

const CameraGrid = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
`;

const CameraFeed = styled.div<{ active: boolean }>`
  aspect-ratio: 16/9;
  background: ${props => props.active ? 'linear-gradient(45deg, #001122, #002244)' : '#333'};
  border: 2px solid ${props => props.active ? props.theme.colors.primary : '#666'};
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
`;

const CameraLabel = styled.div`
  position: absolute;
  bottom: 8px;
  left: 8px;
  background: rgba(0, 0, 0, 0.8);
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.7rem;
`;

const EventsList = styled.div`
  max-height: 300px;
  overflow-y: auto;
`;

const EventItem = styled.div<{ severity: 'low' | 'medium' | 'high' }>`
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  margin-bottom: 8px;
  background: rgba(0, 255, 255, 0.05);
  border-left: 4px solid ${props => {
    switch (props.severity) {
      case 'high': return '#ff6b6b';
      case 'medium': return props.theme.colors.warning;
      default: return props.theme.colors.success;
    }
  }};
  border-radius: 4px;
`;

const EventTime = styled.div`
  font-size: 0.7rem;
  color: ${props => props.theme.colors.textSecondary};
  min-width: 60px;
`;

const EventText = styled.div`
  color: ${props => props.theme.colors.text};
  font-size: 0.8rem;
`;

const ActionButton = styled.button<{ variant?: 'primary' | 'danger' }>`
  background: ${props => {
    switch (props.variant) {
      case 'danger': return '#ff6b6b';
      case 'primary': 
      default: return props.theme.colors.primary;
    }
  }};
  color: #000;
  border: none;
  padding: 12px 24px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s ease;
  margin-right: 8px;
  
  &:hover {
    transform: translateY(-1px);
    box-shadow: ${props => props.theme.shadows.glow};
  }
`;

interface SecurityPanelProps {
  onBack: () => void;
}

const SecurityPanel: React.FC<SecurityPanelProps> = ({ onBack }) => {
  const [threatLevel, setThreatLevel] = useState<'low' | 'medium' | 'high' | 'critical'>('low');
  const [isLockdownActive, setIsLockdownActive] = useState(false);
  const [cameras] = useState([
    { id: 1, name: 'Front Door', active: true },
    { id: 2, name: 'Back Yard', active: true },
    { id: 3, name: 'Garage', active: false },
    { id: 4, name: 'Workshop', active: true },
  ]);
  
  const [events] = useState([
    { time: '14:23', text: 'Motion detected - Front Door Camera', severity: 'low' as const },
    { time: '13:45', text: 'Door sensor triggered - Main Entrance', severity: 'medium' as const },
    { time: '12:30', text: 'System armed successfully', severity: 'low' as const },
    { time: '11:15', text: 'Camera offline - Garage', severity: 'high' as const },
  ]);

  const handleLockdown = () => {
    setIsLockdownActive(!isLockdownActive);
    setThreatLevel(isLockdownActive ? 'low' : 'critical');
  };

  return (
    <PanelContainer>
      <Header>
        <BackButton onClick={onBack}>
          <ArrowLeft size={20} />
        </BackButton>
        <Shield size={24} color="#ff6b6b" />
        <Title>Security Control Center</Title>
        <ThreatLevel level={threatLevel}>
          {threatLevel.toUpperCase()} THREAT
        </ThreatLevel>
      </Header>

      <Content>
        {/* System Status */}
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <CardHeader>
            <CardIcon color="#4ecdc4">
              <Activity size={20} />
            </CardIcon>
            <CardTitle>System Status</CardTitle>
          </CardHeader>

          <MetricGrid>
            <MetricCard>
              <MetricLabel>Cameras Online</MetricLabel>
              <MetricValue>{cameras.filter(c => c.active).length}/{cameras.length}</MetricValue>
            </MetricCard>
            <MetricCard>
              <MetricLabel>Sensors Active</MetricLabel>
              <MetricValue>8/8</MetricValue>
            </MetricCard>
            <MetricCard>
              <MetricLabel>Perimeter Status</MetricLabel>
              <MetricValue>Secured</MetricValue>
            </MetricCard>
            <MetricCard>
              <MetricLabel>Last Patrol</MetricLabel>
              <MetricValue>2h ago</MetricValue>
            </MetricCard>
          </MetricGrid>

          <div>
            <ActionButton 
              variant={isLockdownActive ? 'primary' : 'danger'}
              onClick={handleLockdown}
            >
              {isLockdownActive ? <Unlock size={16} /> : <Lock size={16} />}
              {isLockdownActive ? 'Deactivate Lockdown' : 'Activate Lockdown'}
            </ActionButton>
            <ActionButton>
              <Eye size={16} />
              View All Cameras
            </ActionButton>
          </div>
        </Card>

        {/* Camera Feeds */}
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <CardHeader>
            <CardIcon color="#45b7d1">
              <Camera size={20} />
            </CardIcon>
            <CardTitle>Camera Feeds</CardTitle>
          </CardHeader>

          <CameraGrid>
            {cameras.map((camera) => (
              <CameraFeed key={camera.id} active={camera.active}>
                {camera.active ? (
                  <>
                    <Eye size={24} color="#00ffff" />
                    <CameraLabel>{camera.name}</CameraLabel>
                  </>
                ) : (
                  <>
                    <div style={{ color: '#666' }}>OFFLINE</div>
                    <CameraLabel>{camera.name}</CameraLabel>
                  </>
                )}
              </CameraFeed>
            ))}
          </CameraGrid>
        </Card>

        {/* Recent Events */}
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <CardHeader>
            <CardIcon color="#ff6b6b">
              <AlertTriangle size={20} />
            </CardIcon>
            <CardTitle>Recent Events</CardTitle>
          </CardHeader>

          <EventsList>
            {events.map((event, index) => (
              <EventItem key={index} severity={event.severity}>
                <EventTime>{event.time}</EventTime>
                <EventText>{event.text}</EventText>
              </EventItem>
            ))}
          </EventsList>
        </Card>

        {/* Threat Analysis */}
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <CardHeader>
            <CardIcon color="#96ceb4">
              <Shield size={20} />
            </CardIcon>
            <CardTitle>Threat Analysis</CardTitle>
          </CardHeader>

          <div style={{ color: '#80ccff', lineHeight: 1.6 }}>
            <p>Current threat assessment indicates <strong>{threatLevel}</strong> risk level.</p>
            
            {threatLevel === 'low' && (
              <p>All systems operational. No immediate threats detected. Routine monitoring in progress.</p>
            )}
            
            {threatLevel === 'critical' && (
              <p>LOCKDOWN ACTIVE: All entry points secured. Emergency protocols engaged. Authorities notified.</p>
            )}
            
            <div style={{ marginTop: '16px', padding: '12px', background: 'rgba(0, 255, 255, 0.1)', borderRadius: '6px' }}>
              <strong>Recommendations:</strong>
              <ul style={{ marginTop: '8px', paddingLeft: '20px' }}>
                <li>Repair offline garage camera</li>
                <li>Schedule routine sensor calibration</li>
                <li>Update security protocols</li>
              </ul>
            </div>
          </div>
        </Card>
      </Content>
    </PanelContainer>
  );
};

export default SecurityPanel;