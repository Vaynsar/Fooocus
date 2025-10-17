import React from 'react';
import styled from 'styled-components';
import { ArrowLeft, DollarSign } from 'lucide-react';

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

interface FinancePanelProps {
  onBack: () => void;
}

const FinancePanel: React.FC<FinancePanelProps> = ({ onBack }) => {
  return (
    <PanelContainer>
      <Header>
        <BackButton onClick={onBack}>
          <ArrowLeft size={20} />
        </BackButton>
        <DollarSign size={24} color="#96ceb4" />
        <Title>Financial Management Center</Title>
      </Header>
      
      <div style={{ color: '#80ccff', padding: '20px' }}>
        <p>Financial tracking coming soon...</p>
      </div>
    </PanelContainer>
  );
};

export default FinancePanel;