import React, { useState, useEffect, useRef } from 'react';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Mic, 
  MicOff, 
  Volume2, 
  VolumeX,
  Play,
  Pause,
  RotateCcw,
  Settings
} from 'lucide-react';

const Container = styled.div`
  width: 100vw;
  height: 100vh;
  background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
`;

const Header = styled.div`
  text-align: center;
  margin-bottom: 50px;
`;

const Title = styled.h1`
  font-family: ${props => props.theme.fonts.primary};
  font-size: 3rem;
  color: ${props => props.theme.colors.primary};
  text-shadow: ${props => props.theme.effects.glowStrong};
  margin-bottom: 10px;
`;

const Subtitle = styled.p`
  font-size: 1.2rem;
  color: ${props => props.theme.colors.textSecondary};
  margin: 0;
`;

const VoiceVisualizer = styled.div`
  width: 300px;
  height: 300px;
  border-radius: 50%;
  border: 3px solid ${props => props.theme.colors.primary};
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 50px;
  position: relative;
  background: ${props => props.listening 
    ? `radial-gradient(circle, ${props.theme.colors.primary}20, transparent)`
    : 'rgba(0, 255, 255, 0.05)'
  };
  transition: all 0.3s ease;
  
  ${props => props.listening && `
    animation: pulse 2s infinite;
    box-shadow: ${props.theme.effects.glowStrong};
  `}
  
  @keyframes pulse {
    0%, 100% { 
      transform: scale(1);
      opacity: 1;
    }
    50% { 
      transform: scale(1.05);
      opacity: 0.8;
    }
  }
`;

const VoiceIcon = styled.div`
  font-size: 4rem;
  color: ${props => props.theme.colors.primary};
  transition: all 0.3s ease;
  
  ${props => props.listening && `
    animation: bounce 1s infinite;
  `}
  
  @keyframes bounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
  }
`;

const StatusText = styled.div`
  position: absolute;
  bottom: -40px;
  left: 50%;
  transform: translateX(-50%);
  font-family: ${props => props.theme.fonts.primary};
  font-size: 1.2rem;
  color: ${props => props.theme.colors.primary};
  text-align: center;
`;

const TranscriptArea = styled.div`
  width: 100%;
  max-width: 800px;
  margin-bottom: 30px;
`;

const TranscriptLabel = styled.h3`
  font-family: ${props => props.theme.fonts.primary};
  font-size: 1.5rem;
  color: ${props => props.theme.colors.text};
  margin-bottom: 15px;
  text-align: center;
`;

const TranscriptBox = styled.div`
  background: rgba(0, 255, 255, 0.05);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 12px;
  padding: 20px;
  min-height: 120px;
  font-size: 1.1rem;
  line-height: 1.6;
  color: ${props => props.theme.colors.text};
  backdrop-filter: blur(10px);
  
  .placeholder {
    color: ${props => props.theme.colors.textSecondary};
    font-style: italic;
  }
`;

const ControlPanel = styled.div`
  display: flex;
  gap: 20px;
  align-items: center;
  margin-bottom: 30px;
`;

const ControlButton = styled(motion.button)`
  width: 80px;
  height: 80px;
  border-radius: 50%;
  border: 2px solid ${props => props.theme.colors.primary};
  background: ${props => props.active 
    ? `radial-gradient(circle, ${props.theme.colors.primary}40, transparent)`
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
  
  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
  
  svg {
    width: 32px;
    height: 32px;
  }
`;

const SettingsPanel = styled(motion.div)`
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(0, 0, 0, 0.9);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 12px;
  padding: 30px;
  backdrop-filter: blur(20px);
  z-index: 1000;
  min-width: 400px;
`;

const SettingsHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
`;

const SettingsTitle = styled.h3`
  font-family: ${props => props.theme.fonts.primary};
  font-size: 1.5rem;
  color: ${props => props.theme.colors.primary};
  margin: 0;
`;

const CloseButton = styled.button`
  background: none;
  border: none;
  color: ${props => props.theme.colors.textSecondary};
  cursor: pointer;
  font-size: 1.5rem;
  
  &:hover {
    color: ${props => props.theme.colors.text};
  }
`;

const SettingItem = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  
  .label {
    color: ${props => props.theme.colors.text};
    font-size: 1rem;
  }
  
  .value {
    color: ${props => props.theme.colors.primary};
    font-family: ${props => props.theme.fonts.primary};
  }
`;

const Select = styled.select`
  background: rgba(0, 255, 255, 0.1);
  border: 1px solid ${props => props.theme.colors.primary};
  border-radius: 6px;
  color: ${props => props.theme.colors.text};
  padding: 8px 12px;
  font-size: 0.9rem;
  outline: none;
  
  &:focus {
    box-shadow: ${props => props.theme.effects.glow};
  }
`;

const VoiceInterface = ({ 
  isListening, 
  transcript, 
  onStartListening, 
  onStopListening, 
  isSupported 
}) => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [language, setLanguage] = useState('en-US');
  const [voice, setVoice] = useState('default');
  const [volume, setVolume] = useState(0.8);
  
  const audioRef = useRef(null);
  
  useEffect(() => {
    if (!isSupported) {
      alert('Speech recognition is not supported in this browser. Please use Chrome, Edge, or Safari.');
    }
  }, [isSupported]);
  
  const handleVoiceToggle = () => {
    if (isListening) {
      onStopListening();
    } else {
      onStartListening();
    }
  };
  
  const handlePlayback = () => {
    if (isPlaying) {
      setIsPlaying(false);
      // Stop audio playback
    } else {
      setIsPlaying(true);
      // Start audio playback
    }
  };
  
  const handleClear = () => {
    // Clear transcript
  };
  
  const handleSettings = () => {
    setShowSettings(!showSettings);
  };
  
  return (
    <Container>
      <Header>
        <Title>Voice Interface</Title>
        <Subtitle>Speak naturally with VAYNSAR</Subtitle>
      </Header>
      
      <VoiceVisualizer listening={isListening}>
        <VoiceIcon listening={isListening}>
          {isListening ? <MicOff size={64} /> : <Mic size={64} />}
        </VoiceIcon>
        <StatusText>
          {isListening ? 'Listening...' : 'Click to start'}
        </StatusText>
      </VoiceVisualizer>
      
      <TranscriptArea>
        <TranscriptLabel>Live Transcript</TranscriptLabel>
        <TranscriptBox>
          {transcript ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.3 }}
            >
              {transcript}
            </motion.div>
          ) : (
            <div className="placeholder">
              Your speech will appear here...
            </div>
          )}
        </TranscriptBox>
      </TranscriptArea>
      
      <ControlPanel>
        <ControlButton
          onClick={handleVoiceToggle}
          active={isListening}
          disabled={!isSupported}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
        >
          {isListening ? <MicOff /> : <Mic />}
        </ControlButton>
        
        <ControlButton
          onClick={handlePlayback}
          active={isPlaying}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
        >
          {isPlaying ? <Pause /> : <Play />}
        </ControlButton>
        
        <ControlButton
          onClick={handleClear}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
        >
          <RotateCcw />
        </ControlButton>
        
        <ControlButton
          onClick={handleSettings}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
        >
          <Settings />
        </ControlButton>
      </ControlPanel>
      
      <AnimatePresence>
        {showSettings && (
          <SettingsPanel
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            transition={{ duration: 0.3 }}
          >
            <SettingsHeader>
              <SettingsTitle>Voice Settings</SettingsTitle>
              <CloseButton onClick={handleSettings}>×</CloseButton>
            </SettingsHeader>
            
            <SettingItem>
              <span className="label">Language</span>
              <Select value={language} onChange={(e) => setLanguage(e.target.value)}>
                <option value="en-US">English (US)</option>
                <option value="en-GB">English (UK)</option>
                <option value="es-ES">Spanish</option>
                <option value="fr-FR">French</option>
                <option value="de-DE">German</option>
              </Select>
            </SettingItem>
            
            <SettingItem>
              <span className="label">Voice</span>
              <Select value={voice} onChange={(e) => setVoice(e.target.value)}>
                <option value="default">Default</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
              </Select>
            </SettingItem>
            
            <SettingItem>
              <span className="label">Volume</span>
              <span className="value">{Math.round(volume * 100)}%</span>
            </SettingItem>
            
            <SettingItem>
              <span className="label">Volume</span>
              <input
                type="range"
                min="0"
                max="1"
                step="0.1"
                value={volume}
                onChange={(e) => setVolume(parseFloat(e.target.value))}
                style={{ width: '100px' }}
              />
            </SettingItem>
          </SettingsPanel>
        )}
      </AnimatePresence>
    </Container>
  );
};

export default VoiceInterface;