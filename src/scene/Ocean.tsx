import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useRef, type RefObject } from 'react'
import { ACESFilmicToneMapping, MathUtils, PerspectiveCamera } from 'three'
import { at } from '../utils/timeline.ts'
import { fitCamera, FOV } from './fitCamera.ts'
import Sea from './Sea.tsx'
import { useYacht } from './useYacht.ts'

// Облёт: момент, камера x y z, цель x y z
const path = [
  [0, -47, 4, 25, -1, 3.6, -7],
  [0.22, -38, 4.6, 38, -4, 3, -1],
  [0.5, 3, 3.6, 51, 1, 2, 0],
  [0.78, 42, 5.5, 32, -1, 2.6, 0],
  [1, 47, 11, 27, -3, 1.6, 0],
]

type Props = { progress: RefObject<number>; active: boolean; onReady: () => void }

function World({ progress, onReady }: Omit<Props, 'active'>) {
  const camera = useThree((s) => s.camera)
  const { yacht, setLamps } = useYacht(false)
  const p = useRef(progress.current)

  useFrame(({ clock, size }, dt) => {
    p.current = MathUtils.damp(p.current, progress.current, 3.2, Math.min(dt, 0.1))
    const [x, y, z, tx, ty, tz] = at(path, MathUtils.smoothstep(p.current, 0, 1) * 0.35 + p.current * 0.65)
    const back = fitCamera(camera as PerspectiveCamera, size.width / size.height)
    camera.position.set(tx + (x - tx) * back, y * Math.sqrt(back) + Math.sin(clock.elapsedTime * 0.5) * 0.06, tz + (z - tz) * back)
    camera.lookAt(tx, ty, tz)
  })

  return <Sea yacht={yacht} setLamps={setLamps} time={p} onReady={onReady} />
}

export default function Ocean({ active, ...rest }: Props) {
  return (
    <Canvas
      shadows="percentage"
      dpr={[1, 1.5]}
      frameloop={active ? 'always' : 'never'}
      camera={{ fov: FOV, near: 1, far: 9000, position: [-44, 4, 26] }}
      gl={{ antialias: true, powerPreference: 'high-performance', toneMapping: ACESFilmicToneMapping, toneMappingExposure: 0.95 }}
      onCreated={({ gl }) => { gl.shadowMap.autoUpdate = false }}
    >
      <World {...rest} />
    </Canvas>
  )
}
