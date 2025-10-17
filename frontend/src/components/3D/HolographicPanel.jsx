import React, { useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { Box, Text, Plane } from '@react-three/drei';
import * as THREE from 'three';

const HolographicPanel = ({ position, type }) => {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);
  
  useFrame((state) => {
    if (meshRef.current) {
      // Gentle floating animation
      meshRef.current.position.y = position[1] + Math.sin(state.clock.elapsedTime * 0.5) * 0.1;
      
      // Subtle rotation
      meshRef.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.3) * 0.1;
    }
  });
  
  const getPanelContent = () => {
    switch (type) {
      case 'dashboard':
        return {
          title: 'SYSTEM DASHBOARD',
          data: [
            'CPU: 45%',
            'RAM: 8.2GB / 16GB',
            'GPU: 32%',
            'Network: 125 Mbps',
            'Storage: 2.1TB / 4TB'
          ]
        };
      case 'security':
        return {
          title: 'SECURITY STATUS',
          data: [
            'Cameras: 3 Active',
            'Motion: No Detection',
            'Locks: All Secured',
            'Alarms: Disarmed',
            'Threat Level: Low'
          ]
        };
      default:
        return {
          title: 'INFORMATION',
          data: ['No data available']
        };
    }
  };
  
  const content = getPanelContent();
  
  return (
    <group position={position}>
      {/* Main panel */}
      <Box
        ref={meshRef}
        args={[3, 2, 0.1]}
        onPointerOver={() => setHovered(true)}
        onPointerOut={() => setHovered(false)}
      >
        <meshPhongMaterial
          color="#00ffff"
          transparent
          opacity={0.1}
          side={THREE.DoubleSide}
        />
      </Box>
      
      {/* Panel border */}
      <Box args={[3.1, 2.1, 0.05]} position={[0, 0, -0.05]}>
        <meshBasicMaterial
          color="#00ffff"
          transparent
          opacity={0.3}
          side={THREE.DoubleSide}
        />
      </Box>
      
      {/* Title */}
      <Text
        position={[0, 0.8, 0.1]}
        fontSize={0.2}
        color="#00ffff"
        anchorX="center"
        anchorY="middle"
        font="/fonts/orbitron-bold.woff"
      >
        {content.title}
      </Text>
      
      {/* Data lines */}
      {content.data.map((line, index) => (
        <Text
          key={index}
          position={[0, 0.4 - index * 0.2, 0.1]}
          fontSize={0.12}
          color="#ffffff"
          anchorX="center"
          anchorY="middle"
        >
          {line}
        </Text>
      ))}
      
      {/* Holographic effect lines */}
      <mesh rotation={[0, 0, Math.PI / 4]}>
        <planeGeometry args={[4, 0.02]} />
        <meshBasicMaterial
          color="#00ffff"
          transparent
          opacity={0.3}
          side={THREE.DoubleSide}
        />
      </mesh>
      
      <mesh rotation={[0, 0, -Math.PI / 4]}>
        <planeGeometry args={[4, 0.02]} />
        <meshBasicMaterial
          color="#00ffff"
          transparent
          opacity={0.3}
          side={THREE.DoubleSide}
        />
      </mesh>
      
      {/* Hover effect */}
      {hovered && (
        <mesh>
          <boxGeometry args={[3.2, 2.2, 0.2]} />
          <meshBasicMaterial
            color="#00ffff"
            transparent
            opacity={0.05}
            side={THREE.BackSide}
          />
        </mesh>
      )}
    </group>
  );
};

export default HolographicPanel;