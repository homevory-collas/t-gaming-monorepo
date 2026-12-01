import { useFrame, useThree } from '@react-three/fiber'
import { OrbitControls, Box, Text, Html, Grid } from '@react-three/drei'
import { useRef, useEffect, useState } from 'react'
import * as THREE from 'three'

// Simple player cube for hello-world
function Player() {
  const meshRef = useRef<THREE.Mesh>(null!)
  const [position, setPosition] = useState({ x: 0, y: 1, z: 0 })
  const velocity = useRef({ x: 0, y: 0, z: 0 })
  const keys = useRef<Record<string, boolean>>({})

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => { keys.current[e.code] = true }
    const onKeyUp = (e: KeyboardEvent) => { keys.current[e.code] = false }
    window.addEventListener('keydown', onKeyDown)
    window.addEventListener('keyup', onKeyUp)
    return () => {
      window.removeEventListener('keydown', onKeyDown)
      window.removeEventListener('keyup', onKeyUp)
    }
  }, [])

  useFrame((_, delta) => {
    if (!meshRef.current) return

    const speed = 8
    const accel = 30
    const damp = 12

    // Input
    const input = { x: 0, z: 0 }
    if (keys.current['KeyW'] || keys.current['ArrowUp']) input.z -= 1
    if (keys.current['KeyS'] || keys.current['ArrowDown']) input.z += 1
    if (keys.current['KeyA'] || keys.current['ArrowLeft']) input.x -= 1
    if (keys.current['KeyD'] || keys.current['ArrowRight']) input.x += 1

    // Normalize diagonal
    const len = Math.hypot(input.x, input.z)
    if (len > 0) {
      input.x /= len
      input.z /= len
    }

    // Smooth acceleration
    velocity.current.x += (input.x * speed - velocity.current.x) * Math.min(delta * accel, 1)
    velocity.current.z += (input.z * speed - velocity.current.z) * Math.min(delta * accel, 1)

    // Apply
    const newX = position.x + velocity.current.x * delta
    const newZ = position.z + velocity.current.z * delta

    // Simple bounds
    meshRef.current.position.x = THREE.MathUtils.clamp(newX, -45, 45)
    meshRef.current.position.z = THREE.MathUtils.clamp(newZ, -45, 45)

    setPosition({ x: meshRef.current.position.x, y: 1, z: meshRef.current.position.z })
  })

  return (
    <group ref={meshRef} position={[position.x, position.y, position.z]}>
      <Box
        args={[1.8, 1.8, 1.8]}
        position={[0, 0.9, 0]}
        castShadow
        receiveShadow
      >
        <meshStandardMaterial color="#00ff88" roughness={0.3} metalness={0.7} />
      </Box>
      {/* Head indicator */}
      <Box
        args={[0.6, 0.6, 0.6]}
        position={[0, 2.1, 0.9]}
        castShadow
      >
        <meshStandardMaterial color="#ffcc00" roughness={0.2} metalness={0.8} />
      </Box>
    </group>
  )
}

// Environment
function Environment() {
  return (
    <>
      {/* Ground */}
      <Grid
        args={[100, 100, 2, 2]}
        rotation={[-Math.PI / 2, 0, 0]}
        position={[0, 0, 0]}
        colorCenterLine="#334455"
        colorGrid="#1e2a3a"
        opacity={0.5}
      />
      {/* Lighting */}
      <ambientLight intensity={0.4} color="#88ccff" />
      <directionalLight
        position={[50, 100, 50)}
        intensity={2.5}
        color="#ffffff"
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-near={1}
        shadow-camera-far={200}
        shadow-camera-left={-50}
        shadow-camera-right={50}
        shadow-camera-top={50}
        shadow-camera-bottom={-50}
        shadow-bias={-0.0005}
      />
      {/* Some landmark boxes */}
      <LandmarkBoxes />
    </>
  )
}

function LandmarkBoxes() {
  const positions = [
    [-20, 0, -20], [20, 0, -20], [-20, 0, 20], [20, 0, 20],
    [0, 0, -30], [0, 0, 30], [-30, 0, 0], [30, 0, 0],
  ]
  return (
    <>
      {positions.map((pos, i) => (
        <Box
          key={i}
          args={[4, 8, 4]}
          position={[pos[0], 4, pos[2]]}
          castShadow
          receiveShadow
        >
          <meshStandardMaterial
            color={i % 2 === 0 ? '#1e3a5f' : '#3a1e5f'}
            roughness={0.6}
            metalness={0.2}
          />
        </Box>
      ))}
    </>
  )
}

// HUD
function HUD() {
  const { camera, gl } = useThree()
  const [fps, setFps] = useState(60)

  useFrame(() => {
    setFps(Math.round(1 / gl.getCurrentFrame()?.delta || 0.016))
  })

  return (
    <Html
      style={{
        position: 'absolute',
        top: 16,
        left: 16,
        color: '#00ff88',
        fontFamily: "'JetBrains Mono', monospace",
        fontSize: '14px',
        pointerEvents: 'none',
        textShadow: '0 0 8px #00ff8888',
        zIndex: 100,
      }}
    >
      <div>THE NINTH SKY — PRE-ALPHA</div>
      <div>FPS: {fps}</div>
      <div>Pos: {camera.position.x.toFixed(1)}, {camera.position.y.toFixed(1)}, {camera.position.z.toFixed(1)}</div>
      <div style={{ marginTop: 8, opacity: 0.6, fontSize: '11px' }}>
        WASD / Arrows: Move | Mouse: Orbit Camera
      </div>
    </Html>
  )
}

export default function Game() {
  return (
    <>
      <Environment />
      <Player />
      <OrbitControls
        enablePan={false}
        enableZoom={true}
        minDistance={3}
        maxDistance={30}
        minPolarAngle={0.15}
        maxPolarAngle={Math.PI / 2 - 0.05}
        target={[0, 1.5, 0]}
        autoRotate={false}
        autoRotateSpeed={0.5}
      />
      <HUD />
    </>
  )
}