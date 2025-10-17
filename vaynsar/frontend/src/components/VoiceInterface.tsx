import React, { useState, useEffect, useRef } from 'react';
import styled from 'styled-components';
import { motion, AnimatePresence } from 'framer-motion';
import { Mic, MicOff, Volume2, VolumeX } from 'lucide-react';

import { useWebSocket } from '../hooks/useWebSocket';

const VoiceContainer = styled(motion.div)`
  position: fixed;
  bottom: 80px;
  right: 20px;
  width: 300px;
  background: ${props => props.theme.colors.surface};
  backdrop-filter: blur(10px);
  border: 1px solid ${props => props.theme.colors.glassBorder};
  border-radius: ${props => props.theme.sizes.borderRadiusLarge};
  padding: 20px;
  z-index: 1000;
`;

const VoiceHeader = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
`;

const VoiceTitle = styled.h3`
  color: ${props => props.theme.colors.text};
  font-size: 1.1rem;
  font-weight: 500;
`;

const VoiceControls = styled.div`
  display: flex;
  gap: 8px;
`;

const ControlButton = styled.button<{ active?: boolean }>`
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: 1px solid ${props => props.theme.colors.glassBorder};
  background: ${props => props.active ? props.theme.colors.primary : 'transparent'};
  color: ${props => props.active ? '#000' : props.theme.colors.text};
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
  
  &:hover {
    border-color: ${props => props.theme.colors.primary};
    background: ${props => props.active ? props.theme.colors.primary : 'rgba(0, 255, 255, 0.1)'};
  }
`;

const WaveformContainer = styled.div`
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 16px 0;
  border-radius: 8px;
  background: rgba(0, 255, 255, 0.05);
  border: 1px solid rgba(0, 255, 255, 0.2);
`;

const WaveformBar = styled(motion.div)<{ height: number; active: boolean }>`
  width: 3px;
  background: ${props => props.active ? props.theme.colors.primary : props.theme.colors.textSecondary};
  margin: 0 1px;
  border-radius: 2px;
`;

const TranscriptionArea = styled.div`
  min-height: 60px;
  max-height: 120px;
  overflow-y: auto;
  padding: 12px;
  background: rgba(0, 255, 255, 0.05);
  border: 1px solid rgba(0, 255, 255, 0.2);
  border-radius: 8px;
  margin: 16px 0;
`;

const TranscriptionText = styled.p`
  color: ${props => props.theme.colors.text};
  font-size: 0.9rem;
  line-height: 1.4;
  margin: 0;
`;

const ResponseArea = styled.div`
  min-height: 40px;
  padding: 12px;
  background: rgba(0, 128, 255, 0.1);
  border: 1px solid rgba(0, 128, 255, 0.3);
  border-radius: 8px;
  margin-top: 8px;
`;

const ResponseText = styled.p`
  color: ${props => props.theme.colors.secondary};
  font-size: 0.9rem;
  line-height: 1.4;
  margin: 0;
`;

const StatusIndicator = styled.div<{ status: 'idle' | 'listening' | 'processing' | 'speaking' }>`
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.8rem;
  color: ${props => {
    switch (props.status) {
      case 'listening': return props.theme.colors.success;
      case 'processing': return props.theme.colors.warning;
      case 'speaking': return props.theme.colors.secondary;
      default: return props.theme.colors.textSecondary;
    }
  }};
  margin-top: 12px;
`;

const StatusDot = styled.div<{ status: 'idle' | 'listening' | 'processing' | 'speaking' }>`
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: ${props => {
    switch (props.status) {
      case 'listening': return props.theme.colors.success;
      case 'processing': return props.theme.colors.warning;
      case 'speaking': return props.theme.colors.secondary;
      default: return props.theme.colors.textSecondary;
    }
  }};
  
  ${props => props.status === 'listening' && `
    animation: pulse 2s infinite;
  `}
  
  @keyframes pulse {
    0% { opacity: 1; }
    50% { opacity: 0.3; }
    100% { opacity: 1; }
  }
`;

interface VoiceInterfaceProps {
  isListening: boolean;
  onToggle: () => void;
}

const VoiceInterface: React.FC<VoiceInterfaceProps> = ({ isListening, onToggle }) => {
  const { isConnected, lastMessage, sendMessage } = useWebSocket();
  const [isVisible, setIsVisible] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [status, setStatus] = useState<'idle' | 'listening' | 'processing' | 'speaking'>('idle');
  const [transcription, setTranscription] = useState('');
  const [response, setResponse] = useState('');
  const [waveformData, setWaveformData] = useState<number[]>(Array(20).fill(0));
  
  const recognitionRef = useRef<any>(null);

  useEffect(() => {
    // Initialize speech recognition if available
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = (window as any).webkitSpeechRecognition || (window as any).SpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      
      recognitionRef.current.continuous = true;
      recognitionRef.current.interimResults = true;
      recognitionRef.current.lang = 'en-US';
      
      recognitionRef.current.onstart = () => {
        setStatus('listening');
      };
      
      recognitionRef.current.onresult = (event: any) => {
        let finalTranscript = '';
        let interimTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            finalTranscript += transcript;
          } else {
            interimTranscript += transcript;
          }
        }
        
        setTranscription(finalTranscript || interimTranscript);
        
        if (finalTranscript) {
          setStatus('processing');
          // Send to backend
          sendMessage('text_input', { message: finalTranscript });
        }
      };
      
      recognitionRef.current.onerror = (event: any) => {
        console.error('Speech recognition error:', event.error);
        setStatus('idle');
      };
      
      recognitionRef.current.onend = () => {
        setStatus('idle');
      };
    }
  }, [sendMessage]);

  useEffect(() => {
    if (isListening && recognitionRef.current) {
      try {
        recognitionRef.current.start();
      } catch (error) {
        console.error('Error starting speech recognition:', error);
      }
    } else if (!isListening && recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch (error) {
        console.error('Error stopping speech recognition:', error);
      }
    }
  }, [isListening]);

  useEffect(() => {
    // Handle WebSocket messages
    if (lastMessage) {
      if (lastMessage.type === 'voice_response' || lastMessage.type === 'conversation_update') {
        const responseText = lastMessage.data?.response || lastMessage.conversation?.response;
        if (responseText) {
          setResponse(responseText);
          setStatus('speaking');
          
          // Simulate speaking duration
          setTimeout(() => {
            setStatus('idle');
          }, responseText.length * 50); // Rough estimate
        }
      }
    }
  }, [lastMessage]);

  useEffect(() => {
    // Animate waveform when listening
    if (status === 'listening') {
      const interval = setInterval(() => {
        setWaveformData(prev => 
          prev.map(() => Math.random() * 100)
        );
      }, 100);
      
      return () => clearInterval(interval);
    } else {
      setWaveformData(Array(20).fill(0));
    }
  }, [status]);

  const handleToggleVisibility = () => {
    setIsVisible(!isVisible);
  };

  const handleMuteToggle = () => {
    setIsMuted(!isMuted);
  };

  const getStatusText = () => {
    switch (status) {
      case 'listening': return 'Listening for voice input...';
      case 'processing': return 'Processing your request...';
      case 'speaking': return 'VAYNSAR is responding...';
      default: return 'Voice interface ready';
    }
  };

  // Show/hide based on voice activity or manual toggle
  const shouldShow = isVisible || isListening || status !== 'idle';

  return (
    <AnimatePresence>
      {shouldShow && (
        <VoiceContainer
          initial={{ opacity: 0, x: 300, scale: 0.8 }}
          animate={{ opacity: 1, x: 0, scale: 1 }}
          exit={{ opacity: 0, x: 300, scale: 0.8 }}
          transition={{ type: 'spring', damping: 20, stiffness: 300 }}
        >
          <VoiceHeader>
            <VoiceTitle>Voice Interface</VoiceTitle>
            <VoiceControls>
              <ControlButton 
                active={isListening}
                onClick={onToggle}
                title="Toggle Voice Recognition"
              >
                {isListening ? <Mic size={16} /> : <MicOff size={16} />}
              </ControlButton>
              <ControlButton 
                active={!isMuted}
                onClick={handleMuteToggle}
                title="Toggle Audio Output"
              >
                {isMuted ? <VolumeX size={16} /> : <Volume2 size={16} />}
              </ControlButton>
            </VoiceControls>
          </VoiceHeader>

          {/* Waveform Visualization */}
          <WaveformContainer>
            {waveformData.map((height, index) => (
              <WaveformBar
                key={index}
                height={height}
                active={status === 'listening'}
                animate={{ height: `${Math.max(4, height)}%` }}
                transition={{ duration: 0.1 }}
              />
            ))}
          </WaveformContainer>

          {/* Transcription */}
          {transcription && (
            <TranscriptionArea>
              <TranscriptionText>{transcription}</TranscriptionText>
            </TranscriptionArea>
          )}

          {/* Response */}
          {response && (
            <ResponseArea>
              <ResponseText>{response}</ResponseText>
            </ResponseArea>
          )}

          {/* Status */}
          <StatusIndicator status={status}>
            <StatusDot status={status} />
            {getStatusText()}
          </StatusIndicator>
        </VoiceContainer>
      )}
    </AnimatePresence>
  );
};

export default VoiceInterface;