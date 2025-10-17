import React, { useRef, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Text, Sphere, MeshDistortMaterial, Html } from '@react-three/drei';
import * as THREE from 'three';
import './HolographicUI.css';

// AI Orb Component
function AIOrb({ active }) {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);

  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.3) * 0.1;
      meshRef.current.rotation.y += 0.01;
      
      // Pulse effect when active
      if (active) {
        const scale = 1 + Math.sin(state.clock.elapsedTime * 2) * 0.1;
        meshRef.current.scale.setScalar(scale);
      }
    }
  });

  return (
    <Sphere
      ref={meshRef}
      args={[1, 32, 32]}
      position={[0, 0, 0]}
      onPointerOver={() => setHovered(true)}
      onPointerOut={() => setHovered(false)}
    >
      <MeshDistortMaterial
        color={active ? "#00ffff" : "#0088ff"}
        attach="material"
        distort={0.4}
        speed={2}
        roughness={0.2}
        metalness={0.8}
        emissive={active ? "#00ffff" : "#0044ff"}
        emissiveIntensity={hovered ? 0.8 : 0.5}
        transparent
        opacity={0.8}
      />
    </Sphere>
  );
}

// Holographic Panel Component
function HolographicPanel({ position, rotation, title, content }) {
  return (
    <group position={position} rotation={rotation}>
      <mesh>
        <planeGeometry args={[3, 2]} />
        <meshStandardMaterial
          color="#00ffff"
          transparent
          opacity={0.1}
          side={THREE.DoubleSide}
        />
      </mesh>
      
      <Html
        transform
        distanceFactor={1}
        position={[0, 0, 0.01]}
        style={{
          width: '300px',
          background: 'rgba(0, 255, 255, 0.05)',
          border: '1px solid rgba(0, 255, 255, 0.5)',
          borderRadius: '10px',
          padding: '15px',
          color: '#00ffff',
          fontFamily: 'monospace',
          backdropFilter: 'blur(10px)',
        }}
      >
        <h3 style={{ margin: '0 0 10px 0', fontSize: '16px' }}>{title}</h3>
        <div style={{ fontSize: '12px' }}>{content}</div>
      </Html>
    </group>
  );
}

// Particle Field
function ParticleField() {
  const points = useRef();
  const particleCount = 1000;

  const positions = new Float32Array(particleCount * 3);
  
  for (let i = 0; i < particleCount; i++) {
    positions[i * 3] = (Math.random() - 0.5) * 20;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 20;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 20;
  }

  useFrame((state) => {
    if (points.current) {
      points.current.rotation.y = state.clock.elapsedTime * 0.05;
    }
  });

  return (
    <points ref={points}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={particleCount}
          array={positions}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial
        size={0.02}
        color="#00ffff"
        transparent
        opacity={0.6}
        sizeAttenuation
      />
    </points>
  );
}

// Main Holographic UI
export default function HolographicUI({ status, messages, onSendCommand }) {
  const [inputText, setInputText] = useState('');
  const [isListening, setIsListening] = useState(false);
  const [systemStats, setSystemStats] = useState({
    cpu: 0,
    memory: 0,
    network: 0
  });

  useEffect(() => {
    // Simulate system stats (in production, get from backend)
    const interval = setInterval(() => {
      setSystemStats({
        cpu: Math.random() * 100,
        memory: Math.random() * 100,
        network: Math.random() * 100
      });
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (inputText.trim()) {
      onSendCommand(inputText);
      setInputText('');
    }
  };

  const statusColor = {
    'connected': '#00ff00',
    'connecting': '#ffff00',
    'disconnected': '#ff0000',
    'error': '#ff0000'
  };

  return (
    <div className="holographic-container">
      {/* 3D Scene */}
      <Canvas
        camera={{ position: [0, 0, 5], fov: 75 }}
        style={{ 
          position: 'absolute', 
          top: 0, 
          left: 0, 
          width: '100%', 
          height: '100%',
          background: 'radial-gradient(circle at center, #001a1a 0%, #000000 100%)'
        }}
      >
        <ambientLight intensity={0.3} />
        <pointLight position={[10, 10, 10]} intensity={0.8} color="#00ffff" />
        <pointLight position={[-10, -10, -10]} intensity={0.5} color="#0088ff" />
        
        {/* AI Orb */}
        <AIOrb active={isListening} />
        
        {/* Holographic Panels */}
        <HolographicPanel
          position={[3, 1, -2]}
          rotation={[0, -0.5, 0]}
          title="System Status"
          content={
            <div>
              <div>Status: <span style={{ color: statusColor[status] }}>{status.toUpperCase()}</span></div>
              <div>CPU: {systemStats.cpu.toFixed(1)}%</div>
              <div>Memory: {systemStats.memory.toFixed(1)}%</div>
              <div>Network: {systemStats.network.toFixed(1)}%</div>
            </div>
          }
        />
        
        <HolographicPanel
          position={[-3, 1, -2]}
          rotation={[0, 0.5, 0]}
          title="Recent Activity"
          content={
            <div>
              {messages.slice(-3).map((msg, idx) => (
                <div key={idx} style={{ marginBottom: '5px', fontSize: '10px' }}>
                  {msg.response?.substring(0, 50)}...
                </div>
              ))}
            </div>
          }
        />
        
        {/* Particle Field */}
        <ParticleField />
        
        <OrbitControls 
          enablePan={false}
          enableZoom={true}
          minDistance={3}
          maxDistance={10}
          autoRotate
          autoRotateSpeed={0.5}
        />
      </Canvas>
      
      {/* UI Overlay */}
      <div className="ui-overlay">
        {/* Header */}
        <div className="header">
          <h1 className="title">VAYNSAR</h1>
          <div className="status-indicator" style={{ backgroundColor: statusColor[status] }}></div>
        </div>
        
        {/* Command Input */}
        <div className="command-panel">
          <form onSubmit={handleSubmit}>
            <input
              type="text"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder="Enter command or ask a question..."
              className="command-input"
            />
            <button type="submit" className="command-button">Send</button>
            <button 
              type="button" 
              className="voice-button"
              onClick={() => setIsListening(!isListening)}
            >
              {isListening ? '🎤 Listening...' : '🎤 Voice'}
            </button>
          </form>
        </div>
        
        {/* Message Display */}
        <div className="messages-panel">
          {messages.slice(-5).reverse().map((msg, idx) => (
            <div key={idx} className="message">
              <div className="message-intent">{msg.intent}</div>
              <div className="message-text">{msg.response}</div>
              <div className="message-time">{new Date(msg.timestamp).toLocaleTimeString()}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
