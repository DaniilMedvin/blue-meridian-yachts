import { useFrame, useLoader, useThree } from '@react-three/fiber'
import { useEffect, useMemo, useRef, type RefObject } from 'react'
import { DirectionalLight, Group, PMREMGenerator, RepeatWrapping, Scene, ShaderMaterial, TextureLoader, type WebGLRenderTarget } from 'three'
import { createSky, light, paintSky } from './sky.ts'
import { createWater } from './water.ts'
import type { useYacht } from './useYacht.ts'

type Props = Pick<ReturnType<typeof useYacht>, 'yacht' | 'setLamps'> & {
  /** Время суток по шкале sky.ts: -1 ночь, 0 рассвет, 1 день */
  time: RefObject<number>
  /** Держит солнце с одной стороны в градусах, иначе оно идёт по небу */
  azimuth?: number
  onReady: () => void
}

/** Живое море с яхтой: вода, небо, солнце и отражения. */
export default function Sea({ yacht, setLamps, time, azimuth, onReady }: Props) {
  const { gl, scene } = useThree()
  const waves = useLoader(TextureLoader, './model/waves.webp')
  const boat = useRef<Group>(null)
  const sunLight = useRef<DirectionalLight>(null)
  const lit = useRef(NaN)
  const shaded = useRef(NaN)

  const { sky, water, envScene, envSky, pmrem } = useMemo(() => {
    waves.wrapS = waves.wrapT = RepeatWrapping
    const water = createWater(waves)
    const envSky = createSky()
    const envScene = new Scene()
    envScene.add(envSky)
    return { sky: createSky(), water, envScene, envSky, pmrem: new PMREMGenerator(gl) }
  }, [gl, waves])

  const env = useRef<WebGLRenderTarget>(null)
  useEffect(() => () => {
    env.current?.dispose()
    env.current = null
    lit.current = NaN
    pmrem.dispose()
  }, [pmrem])

  useEffect(() => {
    const id = requestAnimationFrame(() => requestAnimationFrame(onReady))
    return () => cancelAnimationFrame(id)
  }, [onReady])

  useFrame(({ clock }) => {
    const p = time.current
    const t = clock.elapsedTime
    boat.current!.position.y = Math.sin(t * 0.55) * 0.07
    boat.current!.rotation.set(Math.sin(t * 0.42) * 0.006, 0, Math.sin(t * 0.5 + 1) * 0.003)

    const l = light(p, azimuth)
    paintSky(sky, l)
    const w = (water.material as ShaderMaterial).uniforms
    w.time.value = t * 0.45
    w.t.value = t
    w.foamColor.value.copy(l.color).multiplyScalar(l.power * 0.06 * Math.max(0.25, l.dir.y * 2)).add(l.horizon).multiplyScalar(0.62)
    w.sunDirection.value.copy(l.dir)
    w.sunColor.value.copy(l.color).multiplyScalar(0.35)
    w.waterColor.value.setRGB(0.002, 0.012 + 0.04 * Math.max(0, p), 0.024 + 0.075 * Math.max(0, p))
    const sun = sunLight.current!
    sun.position.copy(l.dir).multiplyScalar(60)
    sun.color.copy(l.color)
    sun.intensity = l.power
    setLamps(l.lamps)
    if (!(Math.abs(p - shaded.current) <= 0.004)) {
      shaded.current = p
      gl.shadowMap.needsUpdate = true
    }

    // Отражения неба на корпусе дорогие, а их шаг не заметен: пересчитываем реже
    if (Math.abs(p - lit.current) < 0.012) return
    lit.current = p
    paintSky(envSky, l)
    const next = pmrem.fromScene(envScene, 0, 1, 5000)
    scene.environment = next.texture
    env.current?.dispose()
    env.current = next
  })

  return (
    <>
      <primitive object={sky} />
      <primitive object={water} />
      <group ref={boat}><primitive object={yacht} /></group>
      <directionalLight ref={sunLight} castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-normalBias={0.04}>
        <orthographicCamera attach="shadow-camera" args={[-25, 25, 18, -14, 1, 130]} />
      </directionalLight>
    </>
  )
}

