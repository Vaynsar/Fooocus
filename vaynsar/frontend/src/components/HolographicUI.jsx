import React, { useEffect, useRef } from 'react'
import * as THREE from 'three'

export default function HolographicUI() {
  const containerRef = useRef(null)
  const sceneRef = useRef(null)
  const rendererRef = useRef(null)
  const cameraRef = useRef(null)
  const orbRef = useRef(null)

  useEffect(() => {
    const width = containerRef.current.clientWidth
    const height = containerRef.current.clientHeight

    const scene = new THREE.Scene()
    sceneRef.current = scene

    const camera = new THREE.PerspectiveCamera(60, width / height, 0.1, 1000)
    camera.position.set(0, 0, 8)
    cameraRef.current = camera

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
    renderer.setSize(width, height)
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    containerRef.current.appendChild(renderer.domElement)
    rendererRef.current = renderer

    // Lighting
    const ambient = new THREE.AmbientLight(0x66ffff, 0.6)
    scene.add(ambient)
    const point = new THREE.PointLight(0x00ffff, 1.2, 50)
    point.position.set(0, 2, 6)
    scene.add(point)

    // AI Orb
    const orbGeo = new THREE.SphereGeometry(1.2, 64, 64)
    const orbMat = new THREE.MeshPhongMaterial({
      color: 0x00ffff,
      emissive: 0x004d4d,
      transparent: true,
      opacity: 0.6,
      shininess: 100,
    })
    const orb = new THREE.Mesh(orbGeo, orbMat)
    orbRef.current = orb
    scene.add(orb)

    // Holographic panels (simple planes)
    function createPanel(text, x, y, z) {
      const canvas = document.createElement('canvas')
      canvas.width = 1024
      canvas.height = 256
      const ctx = canvas.getContext('2d')
      ctx.fillStyle = 'rgba(0, 0, 0, 0)'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      ctx.shadowColor = '#00ffff'
      ctx.shadowBlur = 20
      ctx.font = 'bold 72px Sans-Serif'
      ctx.fillStyle = '#7ffcff'
      ctx.fillText(text, 40, 160)

      const texture = new THREE.CanvasTexture(canvas)
      const material = new THREE.MeshBasicMaterial({ map: texture, transparent: true, opacity: 0.85 })
      const geometry = new THREE.PlaneGeometry(6, 1.5)
      const mesh = new THREE.Mesh(geometry, material)
      mesh.position.set(x, y, z)
      return mesh
    }

    const panelLeft = createPanel('System Status', -4, 2.2, 0)
    const panelRight = createPanel('Feeds', 4, -1.8, 0)
    scene.add(panelLeft)
    scene.add(panelRight)

    // Subtle particles
    const particles = new THREE.Group()
    const particleGeo = new THREE.SphereGeometry(0.02, 8, 8)
    const particleMat = new THREE.MeshBasicMaterial({ color: 0x66ffff, transparent: true, opacity: 0.8 })
    for (let i = 0; i < 200; i++) {
      const p = new THREE.Mesh(particleGeo, particleMat.clone())
      p.position.set((Math.random() - 0.5) * 10, (Math.random() - 0.5) * 6, (Math.random() - 0.5) * 6)
      particles.add(p)
    }
    scene.add(particles)

    let frame = 0
    const animate = () => {
      frame += 0.01
      if (orbRef.current) {
        orbRef.current.scale.setScalar(1 + Math.sin(frame) * 0.05)
        orbRef.current.rotation.y += 0.002
      }
      panelLeft.rotation.y = Math.sin(frame * 0.5) * 0.05
      panelRight.rotation.y = -Math.sin(frame * 0.5) * 0.05
      particles.rotation.y += 0.0008

      renderer.render(scene, camera)
      requestAnimationFrame(animate)
    }

    const onResize = () => {
      const w = containerRef.current.clientWidth
      const h = containerRef.current.clientHeight
      renderer.setSize(w, h)
      camera.aspect = w / h
      camera.updateProjectionMatrix()
    }
    window.addEventListener('resize', onResize)

    animate()

    return () => {
      window.removeEventListener('resize', onResize)
      if (rendererRef.current) {
        containerRef.current.removeChild(rendererRef.current.domElement)
      }
    }
  }, [])

  return <div ref={containerRef} style={{ width: '100%', height: '100%' }} />
}
