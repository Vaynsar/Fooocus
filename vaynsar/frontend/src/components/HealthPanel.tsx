import React from 'react';
import styled from 'styled-components';
import { motion } from 'framer-motion';
import { ArrowLeft, Heart, Activity, Target, TrendingUp } from 'lucide-react';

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
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  height: calc(100vh - 140px);
`;

const Card = styled(motion.div)`
  background: ${props => props.theme.colors.surface};
  backdrop-filter: blur(10px);
  border: 1px solid ${props => props.theme.colors.glassBorder};
  border-radius: ${props => props.theme.sizes.borderRadius};
  padding: 20px;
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

interface HealthPanelProps {
  onBack: () => void;
}

const HealthPanel: React.FC<HealthPanelProps> = ({ onBack }) => {
  return (
    <PanelContainer>
      <Header>
        <BackButton onClick={onBack}>
          <ArrowLeft size={20} />
        </BackButton>
        <Heart size={24} color="#4ecdc4" />
        <Title>Health Monitoring Center</Title>
      </Header>

      <Content>
        <Card
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <CardHeader>
            <CardIcon color="#4ecdc4">
              <Activity size={20} />
            </CardIcon>
            <CardTitle>Daily Metrics</CardTitle>
          </CardHeader>
          
          <div style={{ color: '#80ccff' }}>
            <p>Steps: 8,542 / 10,000</p>
            <p>Heart Rate: 72 bpm</p>
            <p>Sleep: 7.5 hours</p>
            <p>Hydration: 6/8 glasses</p>
          </div>
        </Card>

        {/* Add more health cards here */}
      </Content>
    </PanelContainer>
  );
};

export default HealthPanel;