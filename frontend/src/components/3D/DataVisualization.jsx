import React, { useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { Line, Text } from '@react-three/drei';
import * as THREE from 'three';

const DataVisualization = ({ position }) => {
  const groupRef = useRef();
  const [data, setData] = useState([]);
  
  // Generate sample data
  React.useEffect(() => {
    const generateData = () => {
      const points = [];
      for (let i = 0; i < 50; i++) {
        points.push(new THREE.Vector3(
          (i / 50) * 4 - 2,
          Math.sin(i * 0.2) * 0.5 + Math.random() * 0.3,
          Math.cos(i * 0.1) * 0.3
        ));
      }
      setData(points);
    };
    
    generateData();
  }, []);
  
  useFrame((state) => {
    if (groupRef.current) {
      // Gentle rotation
      groupRef.current.rotation.y = state.clock.elapsedTime * 0.1;
    }
  });
  
  return (
    <group ref={groupRef} position={position}>
      {/* Title */}
      <Text
        position={[0, 1.5, 0]}
        fontSize={0.3}
        color="#00ffff"
        anchorX="center"
        anchorY="middle"
      >
        DATA ANALYSIS
      </Text>
      
      {/* Data points */}
      {data.map((point, index) => (
        <mesh key={index} position={point}>
          <sphereGeometry args={[0.02, 8, 8]} />
          <meshBasicMaterial
            color="#00ffff"
            transparent
            opacity={0.8}
          />
        </mesh>
      ))}
      
      {/* Data line */}
      {data.length > 1 && (
        <Line
          points={data}
          color="#00ffff"
          lineWidth={2}
          transparent
          opacity={0.6}
        />
      )}
      
      {/* Grid lines */}
      {Array.from({ length: 10 }, (_, i) => (
        <Line
          key={`grid-x-${i}`}
          points={[
            new THREE.Vector3(-2, -1, 0),
            new THREE.Vector3(2, -1, 0)
          ]}
          color="#0080ff"
          lineWidth={1}
          transparent
          opacity={0.2}
        />
      ))}
      
      {Array.from({ length: 10 }, (_, i) => (
        <Line
          key={`grid-y-${i}`}
          points={[
            new THREE.Vector3(-2, -1, 0),
            new THREE.Vector3(-2, 1, 0)
          ]}
          color="#0080ff"
          lineWidth={1}
          transparent
          opacity={0.2}
        />
      ))}
    </group>
  );
};

export default DataVisualization;