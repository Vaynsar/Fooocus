import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import styled, { ThemeProvider, createGlobalStyle } from 'styled-components';
import { QueryClient, QueryClientProvider } from 'react-query';

import HolographicInterface from './components/HolographicInterface';
import Dashboard from './components/Dashboard';
import VoiceInterface from './components/VoiceInterface';
import SystemStatus from './components/SystemStatus';
import SecurityPanel from './components/SecurityPanel';
import HealthPanel from './components/HealthPanel';
import WorkshopPanel from './components/WorkshopPanel';
import FinancePanel from './components/FinancePanel';
import SettingsPanel from './components/SettingsPanel';

import { WebSocketProvider } from './hooks/useWebSocket';
import { theme } from './styles/theme';

// Global styles
const GlobalStyle = createGlobalStyle`
  * {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
  }

  body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: #000011;
    color: #00ffff;
    overflow: hidden;
    user-select: none;
  }

  #root {
    width: 100vw;
    height: 100vh;
  }

  /* Scrollbar styling */
  ::-webkit-scrollbar {
    width: 8px;
  }

  ::-webkit-scrollbar-track {
    background: rgba(0, 255, 255, 0.1);
  }

  ::-webkit-scrollbar-thumb {
    background: rgba(0, 255, 255, 0.3);
    border-radius: 4px;
  }

  ::-webkit-scrollbar-thumb:hover {
    background: rgba(0, 255, 255, 0.5);
  }
`;

const AppContainer = styled.div`
  width: 100vw;
  height: 100vh;
  position: relative;
  background: radial-gradient(ellipse at center, #000033 0%, #000011 100%);
  overflow: hidden;
`;

const HolographicLayer = styled.div`
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
`;

const UILayer = styled.div`
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 2;
  pointer-events: none;
  
  & > * {
    pointer-events: auto;
  }
`;

const VoiceIndicator = styled.div<{ isListening: boolean }>`
  position: fixed;
  top: 20px;
  right: 20px;
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: ${props => props.isListening 
    ? 'radial-gradient(circle, #00ffff 0%, #0080ff 100%)'
    : 'rgba(0, 255, 255, 0.2)'
  };
  border: 2px solid #00ffff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  z-index: 1000;
  
  &:hover {
    transform: scale(1.1);
    box-shadow: 0 0 20px rgba(0, 255, 255, 0.5);
  }
  
  ${props => props.isListening && `
    animation: pulse 2s infinite;
  `}
  
  @keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(0, 255, 255, 0.7); }
    70% { box-shadow: 0 0 0 10px rgba(0, 255, 255, 0); }
    100% { box-shadow: 0 0 0 0 rgba(0, 255, 255, 0); }
  }
`;

const StatusBar = styled.div`
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: rgba(0, 20, 40, 0.8);
  backdrop-filter: blur(10px);
  border-top: 1px solid rgba(0, 255, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  z-index: 1000;
`;

const StatusItem = styled.div`
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #00ffff;
`;

const StatusIndicator = styled.div<{ status: 'online' | 'offline' | 'warning' }>`
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: ${props => {
    switch (props.status) {
      case 'online': return '#00ff00';
      case 'warning': return '#ffff00';
      case 'offline': return '#ff0000';
      default: return '#888888';
    }
  }};
`;

// Create React Query client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

const App: React.FC = () => {
  const [isListening, setIsListening] = useState(false);
  const [currentView, setCurrentView] = useState<string>('dashboard');
  const [systemStatus, setSystemStatus] = useState({
    nlp: 'online' as const,
    voice: 'online' as const,
    security: 'online' as const,
    workshop: 'warning' as const,
  });

  useEffect(() => {
    // Initialize VAYNSAR
    console.log('🚀 VAYNSAR AI Assistant Initializing...');
    
    // Set up keyboard shortcuts
    const handleKeyPress = (event: KeyboardEvent) => {
      if (event.ctrlKey && event.key === 'v') {
        setIsListening(!isListening);
      }
      
      // View switching shortcuts
      if (event.ctrlKey && event.shiftKey) {
        switch (event.key) {
          case 'D':
            setCurrentView('dashboard');
            break;
          case 'S':
            setCurrentView('security');
            break;
          case 'H':
            setCurrentView('health');
            break;
          case 'W':
            setCurrentView('workshop');
            break;
          case 'F':
            setCurrentView('finance');
            break;
        }
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [isListening]);

  const toggleVoiceListening = () => {
    setIsListening(!isListening);
  };

  const renderCurrentView = () => {
    switch (currentView) {
      case 'dashboard':
        return <Dashboard onViewChange={setCurrentView} />;
      case 'security':
        return <SecurityPanel onBack={() => setCurrentView('dashboard')} />;
      case 'health':
        return <HealthPanel onBack={() => setCurrentView('dashboard')} />;
      case 'workshop':
        return <WorkshopPanel onBack={() => setCurrentView('dashboard')} />;
      case 'finance':
        return <FinancePanel onBack={() => setCurrentView('dashboard')} />;
      case 'settings':
        return <SettingsPanel onBack={() => setCurrentView('dashboard')} />;
      default:
        return <Dashboard onViewChange={setCurrentView} />;
    }
  };

  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider theme={theme}>
        <WebSocketProvider>
          <GlobalStyle />
          <Router>
            <AppContainer>
              {/* Holographic Background Layer */}
              <HolographicLayer>
                <HolographicInterface />
              </HolographicLayer>

              {/* UI Layer */}
              <UILayer>
                <Routes>
                  <Route path="/*" element={renderCurrentView()} />
                </Routes>

                {/* Voice Interface */}
                <VoiceInterface 
                  isListening={isListening}
                  onToggle={toggleVoiceListening}
                />

                {/* Voice Indicator */}
                <VoiceIndicator 
                  isListening={isListening}
                  onClick={toggleVoiceListening}
                  title="Voice Control (Ctrl+V)"
                >
                  🎤
                </VoiceIndicator>

                {/* System Status Bar */}
                <StatusBar>
                  <StatusItem>
                    <StatusIndicator status={systemStatus.nlp} />
                    NLP Engine
                  </StatusItem>
                  <StatusItem>
                    <StatusIndicator status={systemStatus.voice} />
                    Voice System
                  </StatusItem>
                  <StatusItem>
                    <StatusIndicator status={systemStatus.security} />
                    Security
                  </StatusItem>
                  <StatusItem>
                    <StatusIndicator status={systemStatus.workshop} />
                    Workshop
                  </StatusItem>
                  <StatusItem>
                    VAYNSAR v1.0.0 - Operational
                  </StatusItem>
                </StatusBar>
              </UILayer>
            </AppContainer>
          </Router>
        </WebSocketProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
};

export default App;