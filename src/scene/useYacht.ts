import { useLoader } from '@react-three/fiber'
import { useMemo } from 'react'
import { CanvasTexture, Color, Mesh, MeshPhysicalMaterial, MeshStandardMaterial, PointLight, RepeatWrapping, SRGBColorSpace } from 'three'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'

// Яркость светящихся материалов на рассвете
const glow: Record<string, number> = { light: 4, ceiling: 2.2, uwscreen: 1.2, navred: 5, navgreen: 5, uwlight: 8, hullglass: 0.5 }
// Тёплые лампы: салон, мостик, кормовая палуба, бар
const lamps = [[-6, 4.3, 0], [2, 7, 0], [-13.6, 4.3, 0], [-2, 9.9, 0]]

// Свет ламп за бортовым остеклением: сверху ярче, местами шторы. UV корпуса в метрах, тайл 8 × 8 м
function windowGlow() {
  const c = document.createElement('canvas')
  c.width = c.height = 512
  const g = c.getContext('2d')!
  const row = (z: number) => ((((1 - z) / 8) % 1) + 1) % 1 * 512
  for (const [top, bottom] of [[1.72, 0.94], [4.7, 3.3]]) {
    const [y0, h] = [row(top), ((top - bottom) / 8) * 512]
    for (let i = 0; i < 16; i++) {
      const k = [0.9, 0.35, 0.7, 0.12, 0.8, 0.5, 0.2, 0.65][(i * 5) % 8]
      const fade = g.createLinearGradient(0, y0, 0, y0 + h)
      fade.addColorStop(0, `rgb(${255 * k},${255 * k},${255 * k})`)
      fade.addColorStop(1, `rgb(${60 * k},${60 * k},${60 * k})`)
      g.fillStyle = fade
      g.fillRect(i * 32, y0, 30, h)
    }
  }
  const t = new CanvasTexture(c)
  t.flipY = false
  t.colorSpace = SRGBColorSpace
  t.wrapS = t.wrapT = RepeatWrapping
  t.repeat.set(1 / 8, 1 / 8)
  t.anisotropy = 4
  return t
}

export function useYacht(inside: boolean) {
  const gltf = useLoader(GLTFLoader, './model/yacht.glb', (l) => l.setMeshoptDecoder(MeshoptDecoder))

  return useMemo(() => {
    // Сцен несколько, а загруженная модель одна: у каждой свои материалы, отдельные для каждого слоя
    const yacht = gltf.scene.clone()
    const own = new Map<string, MeshStandardMaterial>()
    const glass: MeshPhysicalMaterial[] = []
    const lit = new Map<MeshStandardMaterial, number>()
    yacht.traverse((o) => {
      if (!(o instanceof Mesh)) return
      const [layer, name] = o.name.split('__')
      const m = own.get(o.name) ?? (o.material as MeshStandardMaterial).clone()
      own.set(o.name, m)
      o.material = m
      if (layer === 'frames' || layer === 'engines') o.visible = inside
      const pane = name === 'glass' || name === 'clear'
      o.castShadow = !pane && !(name in glow)
      o.receiveShadow = !pane
      m.envMapIntensity = 0.75
      if (pane) {
        const panel = new MeshPhysicalMaterial({
          color: name === 'glass' ? 0x05080c : 0xcfe0e4, roughness: 0.02, transparent: true, opacity: name === 'glass' ? 0.52 : 0.12, side: 2, depthWrite: false, envMapIntensity: 1.3,
        })
        o.material = panel
        if (name === 'glass') glass.push(panel)
      }
      if (name in glow) {
        if (name === 'uwscreen') {
          m.emissive = new Color(1, 1, 1)
          m.emissiveMap = m.map
        }
        if (name === 'hullglass') {
          m.emissive = new Color(1, 0.55, 0.24)
          m.emissiveMap = windowGlow()
        }
        lit.set(m, glow[name])
      }
    })
    const points = lamps.map(([x, y, z]) => {
      const l = new PointLight(0xffa85c, 0, 9, 1.6)
      l.position.set(x, y, z)
      return l
    })
    yacht.add(...points)

    return {
      yacht,
      setGlass(opacity: number) {
        glass.forEach((m) => { m.opacity = opacity })
      },
      paint(hull: Color, wood: Color) {
        own.get('hull__hull')?.color.copy(hull)
        for (const k of ['deck__teak', 'super__teak']) own.get(k)?.color.copy(wood)
      },
      setLamps(k: number) {
        for (const [m, v] of lit) m.emissiveIntensity = v * k
        for (const l of points) l.intensity = 48 * k
      },
    }
  }, [gltf, inside])
}
