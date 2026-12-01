import React from 'react'
import ReactDOM from 'react-dom/client'
import { Canvas } from '@react-three/fiber'
import { Stats } from 'stats.js'
import Game from './Game'
import './styles/globals.css'

// Performance monitor
const stats = new Stats()
stats.showPanel(0) // 0: fps, 1: ms, 2: mb, 3+: custom
document.body.appendChild(stats.dom)

function animate() {
  stats.begin()
  stats.end()
  requestAnimationFrame(animate)
}
requestAnimationFrame(animate)

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <Canvas
      camera={{ position: [0, 2, 5], fov: 60 }}
      shadows={true}
      gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }}
      onCreated={({ gl }) => {
        gl.setPixelRatio(Math.min(window.devicePixelRatio, 2))
      }}
    >
      <color attach="background" args={['#0a0a0f']} />
      <fog attach="fog" args={['#0a0a0f', 50, 200]} />
      <Game />
    </Canvas>
  </React.StrictMode>
)