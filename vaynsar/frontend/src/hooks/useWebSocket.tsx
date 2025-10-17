import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { io, Socket } from 'socket.io-client';

interface WebSocketContextType {
  socket: Socket | null;
  isConnected: boolean;
  lastMessage: any;
  sendMessage: (type: string, data: any) => void;
}

const WebSocketContext = createContext<WebSocketContextType>({
  socket: null,
  isConnected: false,
  lastMessage: null,
  sendMessage: () => {},
});

interface WebSocketProviderProps {
  children: ReactNode;
}

export const WebSocketProvider: React.FC<WebSocketProviderProps> = ({ children }) => {
  const [socket, setSocket] = useState<Socket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState<any>(null);

  useEffect(() => {
    // Create WebSocket connection
    const newSocket = io('ws://localhost:8000', {
      transports: ['websocket'],
      autoConnect: true,
    });

    // Connection event handlers
    newSocket.on('connect', () => {
      console.log('🔌 Connected to VAYNSAR WebSocket');
      setIsConnected(true);
    });

    newSocket.on('disconnect', () => {
      console.log('🔌 Disconnected from VAYNSAR WebSocket');
      setIsConnected(false);
    });

    newSocket.on('connect_error', (error) => {
      console.error('❌ WebSocket connection error:', error);
      setIsConnected(false);
    });

    // Message handlers
    newSocket.on('message', (data) => {
      console.log('📨 WebSocket message received:', data);
      setLastMessage(data);
    });

    newSocket.on('voice_response', (data) => {
      console.log('🗣️ Voice response received:', data);
      setLastMessage({ type: 'voice_response', data });
    });

    newSocket.on('system_alert', (data) => {
      console.log('🚨 System alert:', data);
      setLastMessage({ type: 'system_alert', data });
    });

    newSocket.on('security_event', (data) => {
      console.log('🔒 Security event:', data);
      setLastMessage({ type: 'security_event', data });
    });

    newSocket.on('device_status_update', (data) => {
      console.log('📱 Device status update:', data);
      setLastMessage({ type: 'device_status_update', data });
    });

    newSocket.on('health_metric_update', (data) => {
      console.log('❤️ Health metric update:', data);
      setLastMessage({ type: 'health_metric_update', data });
    });

    newSocket.on('workshop_update', (data) => {
      console.log('🔧 Workshop update:', data);
      setLastMessage({ type: 'workshop_update', data });
    });

    newSocket.on('conversation_update', (data) => {
      console.log('💬 Conversation update:', data);
      setLastMessage({ type: 'conversation_update', data });
    });

    setSocket(newSocket);

    // Cleanup on unmount
    return () => {
      newSocket.close();
    };
  }, []);

  const sendMessage = (type: string, data: any) => {
    if (socket && isConnected) {
      socket.emit('message', { type, ...data });
    } else {
      console.warn('⚠️ Cannot send message: WebSocket not connected');
    }
  };

  const value: WebSocketContextType = {
    socket,
    isConnected,
    lastMessage,
    sendMessage,
  };

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  );
};

export const useWebSocket = () => {
  const context = useContext(WebSocketContext);
  if (!context) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
};