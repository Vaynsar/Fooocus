import React, { useRef, useState, useEffect } from 'react';
import { useFrame } from '@react-three/fiber';
import { Sphere, Text } from '@react-three/drei';
import * as THREE from 'three';

const AIOrb = ({ position, isListening }) => {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);
  const [pulseIntensity, setPulseIntensity] = useState(0);
  
  useFrame((state) => {
    if (meshRef.current) {
      // Rotate the orb
      meshRef.current.rotation.y += 0.01;
      meshRef.current.rotation.x += 0.005;
      
      // Pulse animation when listening
      if (isListening) {
        const pulse = Math.sin(state.clock.elapsedTime * 4) * 0.2 + 1;
        meshRef.current.scale.setScalar(pulse);
        setPulseIntensity(pulse);
      } else {
        meshRef.current.scale.lerp(new THREE.Vector3(1, 1, 1), 0.1);
        setPulseIntensity(1);
      }
    }
  });
  
  return (
    <group position={position}>
      {/* Main orb */}
      <Sphere
        ref={meshRef}
        args={[1, 32, 32]}
        onPointerOver={() => setHovered(true)}
        onPointerOut={() => setHovered(false)}
      >
        <meshPhongMaterial
          color="#00ffff"
          transparent
          opacity={0.8}
          emissive="#00ffff"
          emissiveIntensity={isListening ? 0.3 : 0.1}
          shininess={100}
        />
      </Sphere>
      
      {/* Inner core */}
      <Sphere args={[0.3, 16, 16]}>
        <meshPhongMaterial
          color="#ffffff"
          transparent
          opacity={0.9}
          emissive="#ffffff"
          emissiveIntensity={0.2}
        />
      </Sphere>
      
      {/* Energy rings */}
      {isListening && (
        <>
          <mesh rotation={[Math.PI / 2, 0, 0]}>
            <ringGeometry args={[1.2, 1.4, 32]} />
            <meshBasicMaterial
              color="#00ffff"
              transparent
              opacity={0.3}
              side={THREE.DoubleSide}
            />
          </mesh>
          <mesh rotation={[0, Math.PI / 2, 0]}>
            <ringGeometry args={[1.2, 1.4, 32]} />
            <meshBasicMaterial
              color="#0080ff"
              transparent
              opacity={0.2}
              side={THREE.DoubleSide}
            />
          </mesh>
        </>
      )}
      
      {/* Status text */}
      <Text
        position={[0, -2, 0]}
        fontSize={0.3}
        color="#00ffff"
        anchorX="center"
        anchorY="middle"
      >
        {isListening ? 'LISTENING' : 'VAYNSAR'}
      </Text>
      
      {/* Hover effect */}
      {hovered && (
        <mesh>
          <sphereGeometry args={[1.5, 32, 32]} />
          <meshBasicMaterial
            color="#00ffff"
            transparent
            opacity={0.1}
            side={THREE.BackSide}
          />
        </mesh>
      )}
    </group>
  );
};

export default AIOrb;