import React, { useEffect, useRef } from 'react'
import * as THREE from 'three'

export default function HolographicUI() {
  const containerRef = useRef(null)

  useEffect(() => {
    const container = containerRef.current
    const width = container.clientWidth || window.innerWidth
    const height = container.clientHeight || window.innerHeight

    const scene = new THREE.Scene()
    const camera = new THREE.PerspectiveCamera(60, width / height, 0.1, 1000)
    camera.position.z = 8

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
    renderer.setSize(width, height)
    container.appendChild(renderer.domElement)

    // Lighting
    const ambient = new THREE.AmbientLight(0x0088aa, 1.5)
    scene.add(ambient)
    const point = new THREE.PointLight(0x00ffff, 1, 100)
    point.position.set(5, 5, 5)
    scene.add(point)

    // AI orb
    const orbGeo = new THREE.SphereGeometry(1.2, 48, 48)
    const orbMat = new THREE.MeshPhongMaterial({
      color: 0x00ffff,
      emissive: 0x004444,
      transparent: true,
      opacity: 0.55,
      shininess: 100,
      side: THREE.DoubleSide
    })
    const orb = new THREE.Mesh(orbGeo, orbMat)
    scene.add(orb)

    // Holographic panel helper
    const createPanel = (text, x, y, scale = 1) => {
      const canvas = document.createElement('canvas')
      canvas.width = 512
      canvas.height = 256
      const ctx = canvas.getContext('2d')
      ctx.clearRect(0, 0, canvas.width, canvas.height)
      ctx.fillStyle = 'rgba(0, 255, 255, 0.1)'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      ctx.strokeStyle = 'rgba(0, 255, 255, 0.6)'
      ctx.lineWidth = 6
      ctx.strokeRect(8, 8, canvas.width - 16, canvas.height - 16)
      ctx.font = '28px sans-serif'
      ctx.fillStyle = 'rgba(200, 255, 255, 0.95)'
      ctx.fillText(text, 24, 64)

      const texture = new THREE.CanvasTexture(canvas)
      const material = new THREE.MeshBasicMaterial({ map: texture, transparent: true, opacity: 0.85 })
      const geometry = new THREE.PlaneGeometry(5 * scale, 2.5 * scale)
      const mesh = new THREE.Mesh(geometry, material)
      mesh.position.set(x, y, 0)
      return mesh
    }

    const panelLeft = createPanel('System Status', -5, 2.5, 0.9)
    const panelRight = createPanel('Sensors & Feeds', 5, -1.5, 0.9)
    scene.add(panelLeft)
    scene.add(panelRight)

    let raf = null
    const animate = () => {
      orb.rotation.y += 0.01
      panelLeft.rotation.y = Math.sin(Date.now() * 0.001) * 0.05
      panelRight.rotation.y = -Math.sin(Date.now() * 0.001) * 0.05
      renderer.render(scene, camera)
      raf = requestAnimationFrame(animate)
    }
    animate()

    const handleResize = () => {
      const w = container.clientWidth || window.innerWidth
      const h = container.clientHeight || window.innerHeight
      renderer.setSize(w, h)
      camera.aspect = w / h
      camera.updateProjectionMatrix()
    }

    window.addEventListener('resize', handleResize)

    return () => {
      cancelAnimationFrame(raf)
      window.removeEventListener('resize', handleResize)
      container.removeChild(renderer.domElement)
      renderer.dispose()
    }
  }, [])

  return <div ref={containerRef} className="holographic-container" />
}
