import React, { useState, useEffect, useRef } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Text, Box, Sphere, Plane } from '@react-three/drei';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Mic, 
  MicOff, 
  Settings, 
  BarChart3, 
  Camera, 
  Home, 
  Brain,
  Zap,
  Shield,
  Wrench
} from 'lucide-react';

// 3D Components
import AIOrb from './3D/AIOrb';
import HolographicPanel from './3D/HolographicPanel';
import DataVisualization from './3D/DataVisualization';

const Container = styled.div`
  width: 100vw;
  height: 100vh;
  position: relative;
  overflow: hidden;
  background: radial-gradient(circle at center, rgba(0, 255, 255, 0.1) 0%, transparent 70%);
`;

const CanvasContainer = styled.div`
  width: 100%;
  height: 100%;
  position: absolute;
  top: 0;
  left: 0;
`;

const UIOverlay = styled.div`
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 10;
`;

const TopBar = styled.div`
  position: absolute;
  top: 20px;
  left: 20px;
  right: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  pointer-events: auto;
`;

const StatusIndicator = styled.div`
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

const VoiceButton = styled(motion.button)`
  width: 80px;
  height: 80px;
  border-radius: 50%;
  border: 2px solid ${props => props.theme.colors.primary};
  background: ${props => props.listening 
    ? `radial-gradient(circle, ${props.theme.colors.primary}20, transparent)`
    : 'rgba(0, 255, 255, 0.1)'
  };
  color: ${props => props.theme.colors.primary};
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
  
  &:hover {
    background: ${props => props.theme.colors.primary}30;
    box-shadow: ${props => props.theme.effects.glow};
  }
  
  svg {
    width: 32px;
    height: 32px;
  }
`;

const ControlPanel = styled.div`
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 15px;
  pointer-events: auto;
`;

const ControlButton = styled(motion.button)`
  width: 60px;
  height: 60px;
  border-radius: 12px;
  border: 1px solid ${props => props.theme.colors.primary};
  background: rgba(0, 255, 255, 0.1);
  color: ${props => props.theme.colors.primary};
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
  
  &:hover {
    background: ${props => props.theme.colors.primary}30;
    box-shadow: ${props => props.theme.effects.glow};
  }
  
  &.active {
    background: ${props => props.theme.colors.primary}40;
    box-shadow: ${props => props.theme.effects.glow};
  }
  
  svg {
    width: 24px;
    height: 24px;
  }
`;

const SidePanel = styled(motion.div)`
  position: absolute;
  top: 0;
  right: 0;
  width: 400px;
  height: 100%;
  background: rgba(0, 0, 0, 0.8);
  border-left: 1px solid ${props => props.theme.colors.primary};
  backdrop-filter: blur(20px);
  padding: 20px;
  pointer-events: auto;
  overflow-y: auto;
`;

const ConversationArea = styled.div`
  height: 100%;
  display: flex;
  flex-direction: column;
`;

const MessageList = styled.div`
  flex: 1;
  overflow-y: auto;
  margin-bottom: 20px;
`;

const Message = styled(motion.div)`
  margin-bottom: 15px;
  padding: 12px 16px;
  border-radius: 12px;
  max-width: 80%;
  
  &.user {
    background: rgba(0, 255, 255, 0.2);
    border: 1px solid ${props => props.theme.colors.primary};
    margin-left: auto;
  }
  
  &.assistant {
    background: rgba(0, 128, 255, 0.2);
    border: 1px solid ${props => props.theme.colors.secondary};
  }
  
  .message-text {
    font-size: 0.9rem;
    line-height: 1.4;
    margin-bottom: 5px;
  }
  
  .message-time {
    font-size: 0.7rem;
    color: ${props => props.theme.colors.textSecondary};
  }
`;

const InputArea = styled.div`
  display: flex;
  gap: 10px;
  align-items: center;
`;

const TextInput = styled.input`
  flex: 1;
  padding: 12px 16px;
  background: rgba(0, 255, 255, 0.1);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 25px;
  color: ${props => props.theme.colors.text};
  font-family: ${props => props.theme.fonts.secondary};
  font-size: 0.9rem;
  outline: none;
  
  &::placeholder {
    color: ${props => props.theme.colors.textSecondary};
  }
  
  &:focus {
    box-shadow: ${props => props.theme.effects.glow};
  }
`;

const SendButton = styled.button`
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: 1px solid ${props => props.theme.colors.primary};
  background: ${props => props.theme.colors.primary};
  color: ${props => props.theme.colors.background};
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  
  &:hover {
    background: ${props => props.theme.colors.secondary};
    box-shadow: ${props => props.theme.effects.glow};
  }
  
  svg {
    width: 20px;
    height: 20px;
  }
`;

const HolographicUI = ({ isConnected, onVoiceCommand }) => {
  const [isListening, setIsListening] = useState(false);
  const [showSidePanel, setShowSidePanel] = useState(false);
  const [activePanel, setActivePanel] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  
  const inputRef = useRef(null);
  
  useEffect(() => {
    // Add welcome message
    setMessages([
      {
        id: 1,
        type: 'assistant',
        text: 'Hello Suryansh, I am VAYNSAR. How can I assist you today?',
        timestamp: new Date()
      }
    ]);
  }, []);
  
  const handleVoiceToggle = () => {
    if (isListening) {
      setIsListening(false);
      // Stop voice recognition
    } else {
      setIsListening(true);
      // Start voice recognition
    }
  };
  
  const handleSendMessage = () => {
    if (!inputText.trim() || isProcessing) return;
    
    const userMessage = {
      id: Date.now(),
      type: 'user',
      text: inputText,
      timestamp: new Date()
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsProcessing(true);
    
    // Simulate AI response
    setTimeout(() => {
      const aiMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        text: `I understand you said: "${userMessage.text}". This is a simulated response from VAYNSAR.`,
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, aiMessage]);
      setIsProcessing(false);
    }, 1000);
  };
  
  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSendMessage();
    }
  };
  
  const handlePanelToggle = (panel) => {
    if (activePanel === panel) {
      setActivePanel(null);
      setShowSidePanel(false);
    } else {
      setActivePanel(panel);
      setShowSidePanel(true);
    }
  };
  
  return (
    <Container>
      <CanvasContainer>
        <Canvas camera={{ position: [0, 0, 5], fov: 75 }}>
          <ambientLight intensity={0.5} />
          <pointLight position={[10, 10, 10]} intensity={1} />
          <pointLight position={[-10, -10, -10]} intensity={0.5} color="#00ffff" />
          
          <AIOrb position={[0, 0, 0]} isListening={isListening} />
          
          {activePanel === 'dashboard' && (
            <HolographicPanel position={[2, 0, 0]} type="dashboard" />
          )}
          
          {activePanel === 'security' && (
            <HolographicPanel position={[-2, 0, 0]} type="security" />
          )}
          
          {activePanel === 'data' && (
            <DataVisualization position={[0, 2, 0]} />
          )}
          
          <OrbitControls enablePan={false} enableZoom={true} enableRotate={true} />
        </Canvas>
      </CanvasContainer>
      
      <UIOverlay>
        <TopBar>
          <StatusIndicator connected={isConnected}>
            <div className="status-dot"></div>
            <div className="status-text">
              {isConnected ? 'VAYNSAR Online' : 'Connecting...'}
            </div>
          </StatusIndicator>
          
          <VoiceButton
            listening={isListening}
            onClick={handleVoiceToggle}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
          >
            {isListening ? <MicOff /> : <Mic />}
          </VoiceButton>
        </TopBar>
        
        <ControlPanel>
          <ControlButton
            className={activePanel === 'dashboard' ? 'active' : ''}
            onClick={() => handlePanelToggle('dashboard')}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
          >
            <BarChart3 />
          </ControlButton>
          
          <ControlButton
            className={activePanel === 'security' ? 'active' : ''}
            onClick={() => handlePanelToggle('security')}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
          >
            <Shield />
          </ControlButton>
          
          <ControlButton
            className={activePanel === 'data' ? 'active' : ''}
            onClick={() => handlePanelToggle('data')}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
          >
            <Brain />
          </ControlButton>
          
          <ControlButton
            onClick={() => setShowSidePanel(!showSidePanel)}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
          >
            <Settings />
          </ControlButton>
        </ControlPanel>
        
        <AnimatePresence>
          {showSidePanel && (
            <SidePanel
              initial={{ x: 400 }}
              animate={{ x: 0 }}
              exit={{ x: 400 }}
              transition={{ type: 'spring', damping: 20, stiffness: 300 }}
            >
              <ConversationArea>
                <MessageList>
                  {messages.map((message) => (
                    <Message
                      key={message.id}
                      className={message.type}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.3 }}
                    >
                      <div className="message-text">{message.text}</div>
                      <div className="message-time">
                        {message.timestamp.toLocaleTimeString()}
                      </div>
                    </Message>
                  ))}
                  
                  {isProcessing && (
                    <Message className="assistant">
                      <div className="message-text">
                        <motion.div
                          animate={{ opacity: [0.5, 1, 0.5] }}
                          transition={{ duration: 1, repeat: Infinity }}
                        >
                          VAYNSAR is thinking...
                        </motion.div>
                      </div>
                    </Message>
                  )}
                </MessageList>
                
                <InputArea>
                  <TextInput
                    ref={inputRef}
                    value={inputText}
                    onChange={(e) => setInputText(e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="Type your message..."
                    disabled={isProcessing}
                  />
                  <SendButton onClick={handleSendMessage} disabled={isProcessing}>
                    <Zap />
                  </SendButton>
                </InputArea>
              </ConversationArea>
            </SidePanel>
          )}
        </AnimatePresence>
      </UIOverlay>
    </Container>
  );
};

export default HolographicUI;