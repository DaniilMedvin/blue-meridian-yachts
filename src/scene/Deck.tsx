import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useEffect, useRef, type RefObject } from 'react'
import { ACESFilmicToneMapping, CatmullRomCurve3, MathUtils, PerspectiveCamera, Vector3 } from 'three'
import { at } from '../utils/timeline.ts'
import Sea from './Sea.tsx'
import { useDrag } from './useDrag.ts'
import { useYacht } from './useYacht.ts'

// Маршрут на уровне глаз: момент, x y z
const route = [
  [0, -29, 3, -4.5],
  [0.05, -25, 2.6, -4],
  [0.12, -19.6, 2.4, -3.05],
  [0.2, -15.9, 4.25, -3.05],
  [0.27, -14.9, 4.25, -2.6],
  [0.34, -13.7, 4.25, -2.55],
  [0.49, -10.3, 6.75, -2.55],
  [0.56, -9.6, 6.75, -3.2],
  [0.63, -8.2, 6.75, -3.68],
  [0.84, 2.3, 6.75, -3.68],
  [0.9, 3.36, 6.75, -2.7],
  [1, 3.75, 6.7, 0],
]
// Куда смотрим: поворот от носа влево и наклон, в градусах
const gaze = [
  [0, -13, 5],
  [0.05, -10, 6],
  [0.12, 0, 9],
  [0.2, -14, 2],
  [0.27, -28, -8],
  [0.34, 0, 14],
  [0.47, 0, 10],
  [0.56, 24, -4],
  [0.66, 6, -3],
  [0.82, 2, -3],
  [0.88, -48, -5],
  [1, 0, -7],
]
const curve = new CatmullRomCurve3(route.map(([, x, y, z]) => new Vector3(x, y, z)), false, 'centripetal')
const steps = route.map(([t], i) => [t, i / (route.length - 1)])

type Props = { progress: RefObject<number>; active: boolean; onReady: () => void }

function World({ progress, onReady }: Omit<Props, 'active'>) {
  const camera = useThree((s) => s.camera)
  const { yacht, setLamps, setGlass } = useYacht(false)
  const time = useRef(0.42)
  const p = useRef(progress.current)
  const look = useRef({ yaw: 0, pitch: 0, x: 0, y: 0 })

  // Изнутри плотная тонировка съедает вид
  useEffect(() => setGlass(0.2), [setGlass])

  useDrag((dx, dy) => {
    const l = look.current
    l.yaw = MathUtils.clamp(l.yaw + dx * 130, -150, 150)
    l.pitch = MathUtils.clamp(l.pitch + dy * 90, -45, 45)
  })

  useFrame(({ size }, delta) => {
    const dt = Math.min(delta, 0.1)
    const before = p.current
    p.current = MathUtils.damp(before, progress.current, 3, dt)
    const l = look.current
    // Пошли дальше — взгляд сам возвращается на маршрут
    const back = 1 - Math.min(1, Math.abs(p.current - before) * 60)
    l.yaw *= back
    l.pitch *= back
    l.x = MathUtils.damp(l.x, l.yaw, 7, dt)
    l.y = MathUtils.damp(l.y, l.pitch, 7, dt)

    const [u] = at(steps, p.current)
    curve.getPoint(u, camera.position)
    const [yaw, pitch] = at(gaze, p.current)
    camera.rotation.set(MathUtils.degToRad(pitch + l.y), MathUtils.degToRad(yaw + l.x - 90), 0, 'YXZ')
    const cam = camera as PerspectiveCamera
    cam.fov = size.width < size.height ? 74 : 58
    cam.updateProjectionMatrix()
  })

  return <Sea yacht={yacht} setLamps={setLamps} time={time} azimuth={-128} onReady={onReady} />
}

export default function Deck({ active, ...rest }: Props) {
  return (
    <Canvas
      shadows="percentage"
      dpr={[1, 1.5]}
      frameloop={active ? 'always' : 'never'}
      camera={{ fov: 58, near: 0.12, far: 9000 }}
      gl={{ antialias: true, powerPreference: 'high-performance', toneMapping: ACESFilmicToneMapping, toneMappingExposure: 0.95 }}
      onCreated={({ gl }) => { gl.shadowMap.autoUpdate = false }}
    >
      <World {...rest} />
    </Canvas>
  )
}
