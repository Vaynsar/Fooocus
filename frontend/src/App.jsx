import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import styled, { ThemeProvider, createGlobalStyle } from 'styled-components';
import { Toaster } from 'react-hot-toast';

// Components
import HolographicUI from './components/HolographicUI';
import Dashboard from './components/Dashboard';
import VoiceInterface from './components/VoiceInterface';
import SystemStatus from './components/SystemStatus';
import Settings from './components/Settings';

// Hooks
import { useWebSocket } from './hooks/useWebSocket';
import { useVoiceRecognition } from './hooks/useVoiceRecognition';

// Theme
const theme = {
  colors: {
    primary: '#00ffff',
    secondary: '#0080ff',
    accent: '#ff0080',
    background: 'rgba(0, 0, 0, 0.9)',
    surface: 'rgba(0, 255, 255, 0.1)',
    text: '#ffffff',
    textSecondary: 'rgba(255, 255, 255, 0.7)',
    success: '#00ff00',
    warning: '#ffff00',
    error: '#ff0000',
  },
  fonts: {
    primary: '"Orbitron", "Courier New", monospace',
    secondary: '"Roboto", sans-serif',
  },
  effects: {
    glow: '0 0 20px rgba(0, 255, 255, 0.5)',
    glowStrong: '0 0 40px rgba(0, 255, 255, 0.8)',
    shadow: '0 0 10px rgba(0, 0, 0, 0.5)',
  }
};

const GlobalStyle = createGlobalStyle`
  @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Roboto:wght@300;400;500;700&display=swap');
  
  * {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
  }
  
  body {
    font-family: ${props => props.theme.fonts.secondary};
    background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
    color: ${props => props.theme.colors.text};
    overflow-x: hidden;
    min-height: 100vh;
  }
  
  #root {
    min-height: 100vh;
  }
  
  /* Scrollbar styling */
  ::-webkit-scrollbar {
    width: 8px;
  }
  
  ::-webkit-scrollbar-track {
    background: rgba(0, 0, 0, 0.3);
  }
  
  ::-webkit-scrollbar-thumb {
    background: ${props => props.theme.colors.primary};
    border-radius: 4px;
  }
  
  ::-webkit-scrollbar-thumb:hover {
    background: ${props => props.theme.colors.secondary};
  }
`;

const AppContainer = styled.div`
  min-height: 100vh;
  position: relative;
  background: radial-gradient(circle at center, rgba(0, 255, 255, 0.05) 0%, transparent 70%);
`;

const LoadingScreen = styled.div`
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: ${props => props.theme.colors.background};
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 9999;
  
  .logo {
    font-family: ${props => props.theme.fonts.primary};
    font-size: 4rem;
    font-weight: 900;
    color: ${props => props.theme.colors.primary};
    text-shadow: ${props => props.theme.effects.glowStrong};
    margin-bottom: 2rem;
    animation: pulse 2s infinite;
  }
  
  .loading-text {
    font-size: 1.2rem;
    color: ${props => props.theme.colors.textSecondary};
    margin-bottom: 2rem;
  }
  
  .loading-bar {
    width: 300px;
    height: 4px;
    background: rgba(0, 255, 255, 0.2);
    border-radius: 2px;
    overflow: hidden;
    
    .progress {
      height: 100%;
      background: linear-gradient(90deg, ${props => props.theme.colors.primary}, ${props => props.theme.colors.secondary});
      border-radius: 2px;
      animation: loading 2s ease-in-out infinite;
    }
  }
  
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.7; }
  }
  
  @keyframes loading {
    0% { width: 0%; }
    100% { width: 100%; }
  }
`;

const ErrorBoundary = styled.div`
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: ${props => props.theme.colors.background};
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 9999;
  
  .error-icon {
    font-size: 4rem;
    color: ${props => props.theme.colors.error};
    margin-bottom: 1rem;
  }
  
  .error-title {
    font-family: ${props => props.theme.fonts.primary};
    font-size: 2rem;
    color: ${props => props.theme.colors.text};
    margin-bottom: 1rem;
  }
  
  .error-message {
    color: ${props => props.theme.colors.textSecondary};
    text-align: center;
    max-width: 500px;
    margin-bottom: 2rem;
  }
  
  .retry-button {
    padding: 12px 24px;
    background: ${props => props.theme.colors.primary};
    color: ${props => props.theme.colors.background};
    border: none;
    border-radius: 6px;
    font-family: ${props => props.theme.fonts.primary};
    font-weight: 700;
    cursor: pointer;
    transition: all 0.3s ease;
    
    &:hover {
      background: ${props => props.theme.colors.secondary};
      box-shadow: ${props => props.theme.effects.glow};
    }
  }
`;

function App() {
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  
  // WebSocket connection
  const { 
    socket, 
    isConnected: wsConnected, 
    lastMessage, 
    sendMessage 
  } = useWebSocket('ws://localhost:8000/ws');
  
  // Voice recognition
  const {
    isListening,
    transcript,
    startListening,
    stopListening,
    isSupported
  } = useVoiceRecognition();
  
  useEffect(() => {
    // Simulate loading
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 3000);
    
    return () => clearTimeout(timer);
  }, []);
  
  useEffect(() => {
    if (wsConnected) {
      setIsConnected(true);
    } else {
      setIsConnected(false);
    }
  }, [wsConnected]);
  
  useEffect(() => {
    if (lastMessage) {
      console.log('Received message:', lastMessage);
      // Handle incoming messages
    }
  }, [lastMessage]);
  
  const handleVoiceCommand = (command) => {
    if (socket && isConnected) {
      sendMessage({
        type: 'text_input',
        text: command
      });
    }
  };
  
  if (error) {
    return (
      <ThemeProvider theme={theme}>
        <GlobalStyle />
        <ErrorBoundary>
          <div className="error-icon">⚠️</div>
          <div className="error-title">VAYNSAR Error</div>
          <div className="error-message">
            {error.message || 'An unexpected error occurred. Please try again.'}
          </div>
          <button 
            className="retry-button"
            onClick={() => window.location.reload()}
          >
            Retry
          </button>
        </ErrorBoundary>
      </ThemeProvider>
    );
  }
  
  if (isLoading) {
    return (
      <ThemeProvider theme={theme}>
        <GlobalStyle />
        <LoadingScreen>
          <div className="logo">VAYNSAR</div>
          <div className="loading-text">Initializing AI Assistant...</div>
          <div className="loading-bar">
            <div className="progress"></div>
          </div>
        </LoadingScreen>
      </ThemeProvider>
    );
  }
  
  return (
    <ThemeProvider theme={theme}>
      <GlobalStyle />
      <Router>
        <AppContainer>
          <Routes>
            <Route 
              path="/" 
              element={
                <HolographicUI 
                  isConnected={isConnected}
                  onVoiceCommand={handleVoiceCommand}
                />
              } 
            />
            <Route 
              path="/dashboard" 
              element={
                <Dashboard 
                  isConnected={isConnected}
                  lastMessage={lastMessage}
                />
              } 
            />
            <Route 
              path="/voice" 
              element={
                <VoiceInterface 
                  isListening={isListening}
                  transcript={transcript}
                  onStartListening={startListening}
                  onStopListening={stopListening}
                  isSupported={isSupported}
                />
              } 
            />
            <Route 
              path="/status" 
              element={
                <SystemStatus 
                  isConnected={isConnected}
                />
              } 
            />
            <Route 
              path="/settings" 
              element={
                <Settings />
              } 
            />
          </Routes>
          
          <Toaster
            position="top-right"
            toastOptions={{
              style: {
                background: theme.colors.surface,
                color: theme.colors.text,
                border: `1px solid ${theme.colors.primary}`,
                boxShadow: theme.effects.glow,
              },
            }}
          />
        </AppContainer>
      </Router>
    </ThemeProvider>
  );
}

export default App;