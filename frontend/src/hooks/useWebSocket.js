import { useState, useEffect, useRef, useCallback } from 'react';
import io from 'socket.io-client';

export const useWebSocket = (url) => {
  const [socket, setSocket] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState(null);
  const [error, setError] = useState(null);
  
  const socketRef = useRef(null);
  
  useEffect(() => {
    // Initialize socket connection
    const newSocket = io(url, {
      transports: ['websocket'],
      autoConnect: true,
    });
    
    socketRef.current = newSocket;
    setSocket(newSocket);
    
    // Connection event handlers
    newSocket.on('connect', () => {
      console.log('WebSocket connected');
      setIsConnected(true);
      setError(null);
    });
    
    newSocket.on('disconnect', () => {
      console.log('WebSocket disconnected');
      setIsConnected(false);
    });
    
    newSocket.on('connect_error', (err) => {
      console.error('WebSocket connection error:', err);
      setError(err);
      setIsConnected(false);
    });
    
    // Message handlers
    newSocket.on('voice_response', (data) => {
      setLastMessage({ type: 'voice_response', data });
    });
    
    newSocket.on('text_response', (data) => {
      setLastMessage({ type: 'text_response', data });
    });
    
    newSocket.on('system_status', (data) => {
      setLastMessage({ type: 'system_status', data });
    });
    
    newSocket.on('notification', (data) => {
      setLastMessage({ type: 'notification', data });
    });
    
    newSocket.on('alert', (data) => {
      setLastMessage({ type: 'alert', data });
    });
    
    newSocket.on('ui_update', (data) => {
      setLastMessage({ type: 'ui_update', data });
    });
    
    // Cleanup on unmount
    return () => {
      newSocket.close();
    };
  }, [url]);
  
  const sendMessage = useCallback((message) => {
    if (socketRef.current && isConnected) {
      socketRef.current.emit('message', message);
    } else {
      console.warn('WebSocket not connected, cannot send message');
    }
  }, [isConnected]);
  
  const sendVoiceAudio = useCallback((audioData) => {
    if (socketRef.current && isConnected) {
      socketRef.current.emit('voice_audio', { audio: audioData });
    }
  }, [isConnected]);
  
  const sendTextInput = useCallback((text) => {
    if (socketRef.current && isConnected) {
      socketRef.current.emit('text_input', { text });
    }
  }, [isConnected]);
  
  const sendUICommand = useCallback((command) => {
    if (socketRef.current && isConnected) {
      socketRef.current.emit('ui_command', { command });
    }
  }, [isConnected]);
  
  return {
    socket,
    isConnected,
    lastMessage,
    error,
    sendMessage,
    sendVoiceAudio,
    sendTextInput,
    sendUICommand,
  };
};