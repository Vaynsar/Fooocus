import React from 'react'
import HolographicUI from './components/HolographicUI.jsx'

export default function App() {
  return (
    <div style={{ width: '100vw', height: '100vh', background: 'radial-gradient(ellipse at center, #001018, #00060a 70%)', overflow: 'hidden' }}>
      <HolographicUI />
    </div>
  )
}
