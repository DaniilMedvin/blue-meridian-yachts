import { BackSide, Color, Mesh, ShaderMaterial, SphereGeometry, Vector3 } from 'three'
import { at } from '../utils/timeline.ts'

// Свет по ходу прокрутки: цвета линейные, -1 — ночь, 0 — рассвет, 1 — день
const zenith = [[-1, 0.008, 0.017, 0.05], [0, 0.05, 0.1, 0.24], [0.35, 0.08, 0.19, 0.44], [1, 0.05, 0.19, 0.55]]
const horizon = [[-1, 0.045, 0.08, 0.17], [0, 0.72, 0.3, 0.19], [0.25, 0.82, 0.48, 0.3], [0.5, 0.72, 0.64, 0.56], [0.75, 0.5, 0.64, 0.76], [1, 0.42, 0.62, 0.82]]
const sunColor = [[-1, 0.42, 0.55, 0.9], [0, 1, 0.42, 0.16], [0.35, 1, 0.66, 0.38], [1, 1, 0.94, 0.85]]
// Высота и азимут солнца (ночью это луна) в градусах, сила света, сила ламп на борту
const sun = [[-1, 24, -52, 3.2, 1.5], [0, 2.5, -24, 2.6, 1], [0.35, 9, 14, 5.5, 0.6], [0.7, 24, 40, 6.5, 0.15], [1, 34, 52, 7, 0.05]]

export function light(p: number, fixedAzimuth?: number) {
  const [elevation, movingAzimuth, power, lamps] = at(sun, p)
  const azimuth = fixedAzimuth ?? movingAzimuth
  const e = (elevation * Math.PI) / 180
  const a = (azimuth * Math.PI) / 180
  return {
    dir: new Vector3(Math.cos(e) * Math.cos(a), Math.sin(e), Math.cos(e) * Math.sin(a)),
    color: new Color().fromArray(at(sunColor, p)),
    zenith: new Color().fromArray(at(zenith, p)),
    horizon: new Color().fromArray(at(horizon, p)),
    power,
    lamps,
  }
}

export function createSky() {
  const sky = new Mesh(
    new SphereGeometry(4000, 48, 24),
    new ShaderMaterial({
      side: BackSide,
      depthWrite: false,
      uniforms: { dir: { value: new Vector3() }, sun: { value: new Color() }, zenith: { value: new Color() }, horizon: { value: new Color() } },
      // Глубина всегда у дальней границы: в отражении воды наклонная плоскость отсечения иначе вырезает в небе чёрные дыры
      vertexShader: 'varying vec3 v; void main(){ v = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_Position.z = gl_Position.w * .99999; }',
      fragmentShader: `
        varying vec3 v; uniform vec3 dir, sun, zenith, horizon;
        void main(){
          vec3 d = normalize(v);
          float c = max(dot(d, dir), 0.), up = max(d.y, 0.);
          vec3 col = mix(horizon, zenith, 1. - exp(-up * 5.));
          col += sun * (.35 * pow(c, 8.) + .5 * pow(c, 90.)) * exp(-up * 2.5);
          col += sun * 9. * smoothstep(.99985, .99995, c);
          // Ниже горизонта — тёмная вода: её видно только в отражениях на корпусе
          col = mix(col, zenith * .3, 1. - smoothstep(-.12, 0., d.y));
          // Дизеринг: без него градиент идёт полосами
          col += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 200.;
          gl_FragColor = vec4(col, 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    }),
  )
  return sky
}

export function paintSky(sky: ReturnType<typeof createSky>, l: ReturnType<typeof light>) {
  const u = sky.material.uniforms
  u.dir.value.copy(l.dir)
  u.sun.value.copy(l.color)
  u.zenith.value.copy(l.zenith)
  u.horizon.value.copy(l.horizon)
}
