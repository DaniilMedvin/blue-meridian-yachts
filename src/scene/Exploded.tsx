import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef, type RefObject } from 'react'
import { ACESFilmicToneMapping, Color, MathUtils, Mesh, MeshStandardMaterial, PerspectiveCamera, PMREMGenerator, Scene } from 'three'
import type { LayerId } from '../data/layers.ts'
import { createSky, light, paintSky } from './sky.ts'
import { useYacht } from './useYacht.ts'

const layerOf: Record<string, LayerId> = { super: 'decks', deck: 'decks', cabins: 'cabins', engines: 'engines', frames: 'frames', hull: 'hull' }
const lift: Record<LayerId, number> = { decks: 13, cabins: 6.5, engines: 0, frames: 0, hull: -7 }
// Простые зоны клика вместо 190 тысяч треугольников: центр и размер в собранном положении
const zones: [LayerId, [number, number, number], [number, number, number]][] = [
  ['decks', [-1, 7, 0], [40, 8.5, 8.6]],
  ['cabins', [2.5, 3.2, 0], [23, 6, 7.4]],
  ['engines', [-12, 0.6, 0], [15, 4.5, 8]],
  ['frames', [7, 1.4, 0], [22, 6.5, 8]],
  ['hull', [0, 1.4, 0], [41, 6.5, 8.6]],
]

type Props = { progress: RefObject<number>; active: boolean; picked: LayerId | null; onPick: (id: LayerId) => void; onReady: () => void }

function World({ progress, picked, onPick, onReady }: Omit<Props, 'active'>) {
  const { gl, scene, camera } = useThree()
  const { yacht, setLamps } = useYacht(true)
  const open = useRef(0)
  const focus = useRef(5)
  const turn = useRef(0)
  const zoom = useRef(1)

  const parts = useMemo(() => {
    const list: { mesh: Mesh; id: LayerId; material: MeshStandardMaterial; color: Color; env: number; glow: number; y: number }[] = []
    setLamps(0.7)
    yacht.traverse((o) => {
      if (!(o instanceof Mesh)) return
      const material = o.material as MeshStandardMaterial
      list.push({ mesh: o, id: layerOf[o.name.split('__')[0]], material, color: material.color.clone(), env: material.envMapIntensity, glow: material.emissiveIntensity, y: o.position.y })
    })
    // Лампы салона рассчитаны на собранную яхту, в разборе светят в пустоту
    yacht.children.filter((c) => 'isPointLight' in c).forEach((c) => { c.visible = false })
    return list
  }, [yacht, setLamps])
  const dim = useRef<Record<LayerId, number>>({ decks: 1, cabins: 1, engines: 1, frames: 1, hull: 1 })
  const hits = useRef<Partial<Record<LayerId, Mesh>>>({})

  useEffect(() => {
    const pmrem = new PMREMGenerator(gl)
    const sky = createSky()
    paintSky(sky, light(0.62))
    const room = new Scene()
    room.add(sky)
    const env = pmrem.fromScene(room, 0, 1, 5000)
    scene.environment = env.texture
    const id = requestAnimationFrame(() => requestAnimationFrame(onReady))
    return () => {
      cancelAnimationFrame(id)
      env.dispose()
      pmrem.dispose()
    }
  }, [gl, scene, onReady])

  useFrame(({ size }, delta) => {
    const dt = Math.min(delta, 0.1)
    const target = picked ? 1 : MathUtils.smoothstep(progress.current, 0.04, 0.6)
    const before = open.current
    open.current = MathUtils.damp(before, target, 4, dt)
    if (Math.abs(before - open.current) > 1e-5) gl.shadowMap.needsUpdate = true

    for (const id in dim.current) {
      const k = id as LayerId
      dim.current[k] = MathUtils.damp(dim.current[k], !picked || picked === k ? 1 : 0.1, 5, dt)
      const hit = hits.current[k]
      if (hit) hit.position.y = zones.find((z) => z[0] === k)![1][1] + lift[k] * open.current
    }
    for (const p of parts) {
      const k = dim.current[p.id]
      // Сжатие геометрии хранит сдвиг сетки в её позиции
      p.mesh.position.y = p.y + lift[p.id] * open.current
      p.material.color.copy(p.color).multiplyScalar(k)
      p.material.envMapIntensity = p.env * k
      p.material.emissiveIntensity = p.glow * k
    }

    // Камера чуть поворачивается с прокруткой и подтягивается к выбранному слою
    turn.current = MathUtils.damp(turn.current, progress.current, 3, dt)
    const mid = 4 + 3.5 * open.current
    focus.current = MathUtils.damp(focus.current, picked ? MathUtils.lerp(mid, lift[picked] + 3, 0.55) : mid, 3, dt)
    const cam = camera as PerspectiveCamera
    const narrow = size.width < 861
    zoom.current = MathUtils.damp(zoom.current, picked ? 0.9 : 1, 3, dt)
    const a = 2.45 - turn.current * 0.65
    const r = (narrow ? 92 * Math.max(1, 0.86 / (size.width / size.height)) : 74) * zoom.current + 18 * open.current
    cam.position.set(Math.cos(a) * r, focus.current + 13 + 16 * open.current, Math.sin(a) * r)
    cam.lookAt(0, focus.current, 0)
    // На широком экране слева панель, на узком она снизу
    cam.setViewOffset(size.width, size.height, narrow ? 0 : -size.width * 0.17, narrow ? size.height * 0.2 : 0, size.width, size.height)
  })

  return (
    <>
      <primitive object={yacht} />
      {zones.map(([id, position, scale]) => (
        <mesh
          key={id}
          ref={(m) => { if (m) hits.current[id] = m }}
          visible={false}
          position={position}
          scale={scale}
          onClick={(e) => { e.stopPropagation(); onPick(id) }}
          onPointerOver={(e) => { e.stopPropagation(); gl.domElement.style.cursor = 'pointer' }}
          onPointerOut={() => { gl.domElement.style.cursor = '' }}
        >
          <boxGeometry />
        </mesh>
      ))}
      <directionalLight position={[-30, 42, 38]} intensity={4.2} color={0xffe2c0} castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-normalBias={0.04}>
        <orthographicCamera attach="shadow-camera" args={[-30, 30, 28, -24, 1, 130]} />
      </directionalLight>
      <directionalLight position={[40, 18, -40]} intensity={2.4} color={0x7fa6ff} />
    </>
  )
}

export default function Exploded({ active, ...rest }: Props) {
  return (
    <Canvas
      shadows="percentage"
      dpr={[1, 1.5]}
      frameloop={active ? 'always' : 'never'}
      camera={{ fov: 27, near: 5, far: 400 }}
      gl={{ antialias: true, alpha: true, toneMapping: ACESFilmicToneMapping }}
      onCreated={({ gl }) => { gl.shadowMap.autoUpdate = false; gl.shadowMap.needsUpdate = true }}
    >
      <World {...rest} />
    </Canvas>
  )
}
