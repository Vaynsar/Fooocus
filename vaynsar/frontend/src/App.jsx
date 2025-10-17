import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './components/Dashboard';
import HolographicUI from './components/HolographicUI';
import SecurityPanel from './components/SecurityPanel';
import AutomationPanel from './components/AutomationPanel';
import './App.css';

function App() {
  const [wsConnection, setWsConnection] = useState(null);
  const [vaynserStatus, setVaynserStatus] = useState('connecting');
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    // Connect to WebSocket
    const ws = new WebSocket('ws://localhost:8000/ws');
    
    ws.onopen = () => {
      console.log('Connected to VAYNSAR');
      setVaynserStatus('connected');
      setWsConnection(ws);
    };
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      console.log('Received:', data);
      
      if (data.type === 'response') {
        setMessages(prev => [...prev, data.data]);
      }
    };
    
    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      setVaynserStatus('error');
    };
    
    ws.onclose = () => {
      console.log('Disconnected from VAYNSAR');
      setVaynserStatus('disconnected');
    };
    
    // Cleanup
    return () => {
      if (ws) {
        ws.close();
      }
    };
  }, []);

  const sendCommand = (text) => {
    if (wsConnection && wsConnection.readyState === WebSocket.OPEN) {
      wsConnection.send(JSON.stringify({
        type: 'command',
        text: text,
        session_id: 'web_ui'
      }));
    }
  };

  return (
    <Router>
      <div className="App">
        <HolographicUI 
          status={vaynserStatus}
          messages={messages}
          onSendCommand={sendCommand}
        />
        
        <Routes>
          <Route path="/" element={<Dashboard wsConnection={wsConnection} />} />
          <Route path="/security" element={<SecurityPanel />} />
          <Route path="/automation" element={<AutomationPanel />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
