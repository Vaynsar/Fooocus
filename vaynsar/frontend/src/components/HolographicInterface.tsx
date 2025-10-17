import React, { useRef, useMemo, useEffect } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { 
  OrbitControls, 
  Sphere, 
  Ring, 
  Text, 
  Float, 
  Stars,
  Effects
} from '@react-three/drei';
import { 
  Vector3, 
  Color, 
  Mesh, 
  MeshBasicMaterial,
  DoubleSide,
  AdditiveBlending
} from 'three';
import * as THREE from 'three';

// AI Core Orb Component
const AICore: React.FC = () => {
  const meshRef = useRef<Mesh>(null);
  const materialRef = useRef<MeshBasicMaterial>(null);
  
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.5) * 0.1;
      meshRef.current.rotation.y += 0.01;
      meshRef.current.rotation.z = Math.cos(state.clock.elapsedTime * 0.3) * 0.05;
    }
    
    if (materialRef.current) {
      // Pulsing glow effect
      const intensity = 0.5 + Math.sin(state.clock.elapsedTime * 2) * 0.3;
      materialRef.current.opacity = intensity;
    }
  });

  return (
    <Float speed={2} rotationIntensity={0.5} floatIntensity={0.5}>
      <Sphere ref={meshRef} args={[1, 32, 32]} position={[0, 0, 0]}>
        <meshBasicMaterial
          ref={materialRef}
          color="#00ffff"
          transparent
          opacity={0.6}
          wireframe
        />
      </Sphere>
      
      {/* Inner core */}
      <Sphere args={[0.3, 16, 16]} position={[0, 0, 0]}>
        <meshBasicMaterial
          color="#ffffff"
          transparent
          opacity={0.8}
        />
      </Sphere>
    </Float>
  );
};

// Holographic Rings
const HolographicRings: React.FC = () => {
  const ringsRef = useRef<THREE.Group>(null);
  
  useFrame((state) => {
    if (ringsRef.current) {
      ringsRef.current.rotation.y += 0.005;
      ringsRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.2) * 0.1;
    }
  });

  const rings = useMemo(() => {
    return Array.from({ length: 5 }, (_, i) => (
      <Ring
        key={i}
        args={[2 + i * 0.5, 2.1 + i * 0.5, 64]}
        position={[0, 0, 0]}
        rotation={[Math.PI / 2 + i * 0.2, 0, i * 0.3]}
      >
        <meshBasicMaterial
          color="#00ffff"
          transparent
          opacity={0.3 - i * 0.05}
          side={DoubleSide}
        />
      </Ring>
    ));
  }, []);

  return <group ref={ringsRef}>{rings}</group>;
};

// Data Streams
const DataStream: React.FC<{ position: Vector3; direction: Vector3 }> = ({ 
  position, 
  direction 
}) => {
  const pointsRef = useRef<THREE.Points>(null);
  
  const particles = useMemo(() => {
    const positions = new Float32Array(100 * 3);
    const colors = new Float32Array(100 * 3);
    
    for (let i = 0; i < 100; i++) {
      positions[i * 3] = position.x + Math.random() * 0.1;
      positions[i * 3 + 1] = position.y + Math.random() * 0.1;
      positions[i * 3 + 2] = position.z + Math.random() * 0.1;
      
      colors[i * 3] = 0; // R
      colors[i * 3 + 1] = 1; // G
      colors[i * 3 + 2] = 1; // B
    }
    
    return { positions, colors };
  }, [position]);
  
  useFrame((state) => {
    if (pointsRef.current) {
      const positions = pointsRef.current.geometry.attributes.position.array as Float32Array;
      
      for (let i = 0; i < 100; i++) {
        positions[i * 3] += direction.x * 0.01;
        positions[i * 3 + 1] += direction.y * 0.01;
        positions[i * 3 + 2] += direction.z * 0.01;
        
        // Reset particles that go too far
        if (positions[i * 3] > 10 || positions[i * 3] < -10) {
          positions[i * 3] = position.x;
          positions[i * 3 + 1] = position.y;
          positions[i * 3 + 2] = position.z;
        }
      }
      
      pointsRef.current.geometry.attributes.position.needsUpdate = true;
    }
  });

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={100}
          array={particles.positions}
          itemSize={3}
        />
        <bufferAttribute
          attach="attributes-color"
          count={100}
          array={particles.colors}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial
        size={0.02}
        vertexColors
        transparent
        opacity={0.8}
        blending={AdditiveBlending}
      />
    </points>
  );
};

// Holographic Text
const HolographicText: React.FC<{ 
  text: string; 
  position: Vector3; 
  size?: number;
}> = ({ text, position, size = 0.3 }) => {
  const textRef = useRef<Mesh>(null);
  
  useFrame((state) => {
    if (textRef.current) {
      textRef.current.lookAt(state.camera.position);
    }
  });

  return (
    <Text
      ref={textRef}
      position={position}
      fontSize={size}
      color="#00ffff"
      anchorX="center"
      anchorY="middle"
      font="/fonts/orbitron-regular.woff"
    >
      {text}
    </Text>
  );
};

// Main Holographic Scene
const HolographicScene: React.FC = () => {
  const { camera } = useThree();
  
  useEffect(() => {
    camera.position.set(0, 2, 8);
  }, [camera]);

  const dataStreams = useMemo(() => [
    { position: new Vector3(-3, 0, 0), direction: new Vector3(0.1, 0, 0) },
    { position: new Vector3(3, 0, 0), direction: new Vector3(-0.1, 0, 0) },
    { position: new Vector3(0, -3, 0), direction: new Vector3(0, 0.1, 0) },
    { position: new Vector3(0, 3, 0), direction: new Vector3(0, -0.1, 0) },
  ], []);

  return (
    <>
      {/* Background */}
      <Stars 
        radius={100} 
        depth={50} 
        count={5000} 
        factor={4} 
        saturation={0} 
        fade 
        speed={1}
      />
      
      {/* Lighting */}
      <ambientLight intensity={0.2} />
      <pointLight position={[10, 10, 10]} intensity={0.5} color="#00ffff" />
      <pointLight position={[-10, -10, -10]} intensity={0.3} color="#0080ff" />
      
      {/* AI Core */}
      <AICore />
      
      {/* Holographic Rings */}
      <HolographicRings />
      
      {/* Data Streams */}
      {dataStreams.map((stream, index) => (
        <DataStream
          key={index}
          position={stream.position}
          direction={stream.direction}
        />
      ))}
      
      {/* Holographic Text Labels */}
      <HolographicText 
        text="VAYNSAR" 
        position={new Vector3(0, 2.5, 0)} 
        size={0.5}
      />
      <HolographicText 
        text="AI ASSISTANT" 
        position={new Vector3(0, -2.5, 0)} 
        size={0.2}
      />
      <HolographicText 
        text="SECURITY" 
        position={new Vector3(-4, 1, 0)} 
        size={0.15}
      />
      <HolographicText 
        text="WORKSHOP" 
        position={new Vector3(4, 1, 0)} 
        size={0.15}
      />
      <HolographicText 
        text="HEALTH" 
        position={new Vector3(-4, -1, 0)} 
        size={0.15}
      />
      <HolographicText 
        text="RESEARCH" 
        position={new Vector3(4, -1, 0)} 
        size={0.15}
      />
      
      {/* Controls */}
      <OrbitControls
        enablePan={false}
        enableZoom={true}
        enableRotate={true}
        minDistance={5}
        maxDistance={15}
        minPolarAngle={Math.PI / 6}
        maxPolarAngle={Math.PI - Math.PI / 6}
        autoRotate
        autoRotateSpeed={0.5}
      />
    </>
  );
};

// Main Component
const HolographicInterface: React.FC = () => {
  return (
    <Canvas
      camera={{ position: [0, 2, 8], fov: 60 }}
      style={{ 
        width: '100%', 
        height: '100%',
        background: 'transparent'
      }}
      gl={{ 
        antialias: true, 
        alpha: true,
        powerPreference: "high-performance"
      }}
    >
      <HolographicScene />
    </Canvas>
  );
};

export default HolographicInterface;