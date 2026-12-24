import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useMemo, useRef } from 'react'
import { ACESFilmicToneMapping, Color, MathUtils, PerspectiveCamera } from 'three'
import type { Choice } from '../data/options.ts'
import { fitCamera, FOV } from './fitCamera.ts'
import Sea from './Sea.tsx'
import { useDrag } from './useDrag.ts'
import { useYacht } from './useYacht.ts'

type Props = { choice: Choice; active: boolean; onReady: () => void }

function World({ choice, onReady }: Omit<Props, 'active'>) {
  const camera = useThree((s) => s.camera)
  const { yacht, setLamps, paint } = useYacht(false)
  const time = useRef(choice.time.at)
  const angle = useRef(0.62)
  const wanted = useRef(0.62)
  const [hull, wood, target] = useMemo(() => [new Color().fromArray(choice.hull.color), new Color().fromArray(choice.wood.color), new Color()], []) // eslint-disable-line react-hooks/exhaustive-deps

  useDrag((dx) => { wanted.current += dx * 3.6 })

  useFrame(({ size }, delta) => {
    const dt = Math.min(delta, 0.1)
    time.current = MathUtils.damp(time.current, choice.time.at, 2.2, dt)
    const k = 1 - Math.exp(-5 * dt)
    hull.lerp(target.fromArray(choice.hull.color), k)
    wood.lerp(target.fromArray(choice.wood.color), k)
    paint(hull, wood)

    angle.current = MathUtils.damp(angle.current, wanted.current, 6, dt)
    const r = 56 * fitCamera(camera as PerspectiveCamera, size.width / size.height)
    camera.position.set(Math.cos(angle.current) * r, 11, Math.sin(angle.current) * r)
    camera.lookAt(0, 5.6, 0)
  })

  return <Sea yacht={yacht} setLamps={setLamps} time={time} azimuth={72} onReady={onReady} />
}

export default function Studio({ active, ...rest }: Props) {
  return (
    <Canvas
      shadows="percentage"
      dpr={[1, 1.5]}
      frameloop={active ? 'always' : 'never'}
      camera={{ fov: FOV, near: 1, far: 9000 }}
      gl={{ antialias: true, powerPreference: 'high-performance', toneMapping: ACESFilmicToneMapping, toneMappingExposure: 0.95 }}
      onCreated={({ gl }) => { gl.shadowMap.autoUpdate = false }}
    >
      <World {...rest} />
    </Canvas>
  )
}
