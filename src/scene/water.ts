import { Color, DataTexture, HalfFloatType, LinearFilter, LinearMipmapLinearFilter, DataUtils, PlaneGeometry, RedFormat, ShaderMaterial, type Texture } from 'three'
import { Water } from 'three/examples/jsm/objects/Water.js'

// Участок моря вокруг яхты, для которого известно расстояние до борта, в метрах
const [W, H] = [72, 40]
const [NX, NY] = [288, 160]
// Зеркало ниже поверхности: иначе во впадинах волн отражение борта обрывается
const SINK = 0.35

/** Полуширина корпуса на ватерлинии, та же формула, что Y(x, 0) в model/yacht.py */
function halfWidth(x: number) {
  const t = (x + 20.5) / 38.9
  const aft = Math.max(0, 0.45 - t) / 0.45
  return 4.08 * (1 - 0.05 * aft ** 2) * (1 - Math.max(0, (t - 0.42) / 0.58) ** 1.95)
}

/** Расстояние от точки воды до борта: снаружи больше нуля, внутри меньше */
function hullField() {
  const line = [[-20.5, 0], ...Array.from({ length: 65 }, (_, i) => -20.5 + (38.9 * i) / 64).map((x) => [x, halfWidth(x)])]
  const data = new Uint16Array(NX * NY)
  for (let j = 0; j < NY; j++) {
    for (let i = 0; i < NX; i++) {
      const x = ((i + 0.5) / NX - 0.5) * W
      const y = Math.abs(((j + 0.5) / NY - 0.5) * H)
      let best = Infinity
      for (let k = 1; k < line.length; k++) {
        const [ax, ay] = line[k - 1]
        const [dx, dy] = [line[k][0] - ax, line[k][1] - ay]
        const t = Math.min(1, Math.max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = Math.min(best, Math.hypot(x - ax - dx * t, y - ay - dy * t))
      }
      const inside = x > -20.5 && x < 18.4 && y < halfWidth(x)
      data[j * NX + i] = DataUtils.toHalfFloat(inside ? -best : best)
    }
  }
  const t = new DataTexture(data, NX, NY, RedFormat, HalfFloatType)
  t.minFilter = t.magFilter = LinearFilter
  t.needsUpdate = true
  return t
}

const common = /* glsl */ `
  uniform float t;
  uniform sampler2D field;
  float toHull(vec2 p) { return texture2D(field, p / vec2(${W}., ${H}.) + .5).r; }`

const vertexShader = /* glsl */ `
  uniform mat4 textureMatrix;
  varying vec4 mirrorCoord;
  varying vec4 worldPosition;
  #include <common>
  #include <shadowmap_pars_vertex>
  varying vec3 surge;
  ${common}
  float wave(vec2 p, vec2 dir, float len, float amp) {
    float k = 6.2832 / len;
    return amp * sin(dot(p, dir) * k - t * sqrt(9.8 * k) * .8);
  }
  // Высота волны. У борта она удваивается: вода набегает и откатывается
  float swell(vec2 p) {
    float h = wave(p, vec2(.92, .39), 17., .06) + wave(p, vec2(-.34, .94), 10.3, .045) + wave(p, vec2(.6, -.8), 6.1, .03) + wave(p, vec2(-.8, -.6), 3.9, .016);
    return h * exp(-dot(p, p) / 8100.) * (1. + exp(-max(toHull(p), 0.) / 1.1));
  }
  void main() {
    worldPosition = modelMatrix * vec4(position, 1.);
    vec2 p = worldPosition.xz;
    float h = swell(p);
    surge = vec3(h, vec2(swell(p + vec2(.1, 0)) - h, swell(p + vec2(0, .1)) - h) / .1);
    worldPosition.y += ${SINK} + h;
    mirrorCoord = textureMatrix * worldPosition;
    vec4 mvPosition = viewMatrix * worldPosition;
    gl_Position = projectionMatrix * mvPosition;
    #include <beginnormal_vertex>
    #include <defaultnormal_vertex>
    #include <shadowmap_vertex>
  }`

const fragmentShader = /* glsl */ `
  uniform sampler2D mirrorSampler, normalSampler;
  uniform float time, size, distortionScale;
  uniform vec3 sunColor, sunDirection, eye, waterColor, foamColor;
  varying vec4 mirrorCoord;
  varying vec4 worldPosition;
  // Высота волны и её наклон по x и z
  varying vec3 surge;
  #include <common>
  #include <packing>
  #include <bsdfs>
  #include <lights_pars_begin>
  #include <shadowmap_pars_fragment>
  #include <shadowmask_pars_fragment>
  ${common}

  vec3 ripples(vec2 uv) {
    vec4 n = texture2D(normalSampler, uv / 103. + time * vec2(1. / 17., 1. / 29.))
      + texture2D(normalSampler, uv / 107. - time * vec2(-1. / 19., 1. / 31.))
      + texture2D(normalSampler, uv / vec2(8907., 9803.) + time * vec2(1. / 101., 1. / 97.))
      + texture2D(normalSampler, uv / vec2(1091., 1027.) - time * vec2(1. / 109., -1. / 113.));
    return n.xzy * .5 - 1.;
  }
  vec2 hash(vec2 p) { return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453); }
  float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3. - 2. * f);
    return mix(mix(hash(i).x, hash(i + vec2(1, 0)).x, f.x), mix(hash(i + vec2(0, 1)).x, hash(i + 1.).x, f.x), f.y);
  }
  float froth(vec2 p) { return noise(p) * .5 + noise(p * 2.3 + 5.) * .3 + noise(p * 5.1 + 9.) * .2; }
  // До центра ближайшего пузыря и его размер
  vec2 bubbles(vec2 p) {
    vec2 i = floor(p), f = fract(p), best = vec2(9., 0.);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
      vec2 g = vec2(x, y), o = hash(i + g);
      float d = length(g + .5 + .35 * sin(t * .7 + 6.2832 * o) - f);
      if (d < best.x) best = vec2(d, o.y);
    }
    return best;
  }

  void main() {
    vec2 p = worldPosition.xz;
    float d = toHull(p);
    vec3 toEye = eye - worldPosition.xyz;
    float near = inversesqrt(dot(toEye, toEye));
    vec3 view = toEye * near;

    vec3 n = ripples(p * size) * vec3(1.5, 1., 1.5);
    vec2 slope = surge.yz;
    // Круги, отбитые бортом: расходятся от корпуса и гаснут за несколько метров
    vec2 away = normalize(vec2(toHull(p + vec2(.4, 0)) - d, toHull(p + vec2(0, .4)) - d) + 1e-5);
    float patchy = noise(p * .22 + t * .05);
    float rd = d + noise(p * .7) * .5;
    float ring = cos(rd * 4.6 - t * 2.6) * .24 + cos(rd * 7.9 - t * 3.7) * .13;
    slope += away * ring * exp(-max(d, 0.) / 4.) * smoothstep(.1, .55, patchy) * step(d, 14.);
    n = normalize(n - vec3(slope.x, 0., slope.y) * n.y);

    vec3 halfway = reflect(-sunDirection, n);
    vec3 specular = pow(max(0., dot(view, halfway)), 100.) * sunColor * 2.;
    vec3 diffuse = max(dot(sunDirection, n), 0.) * sunColor * .5;

    vec2 right = vec2(viewMatrix[0][0], viewMatrix[2][0]);
    vec2 tilt = vec2(n.x * right.x + n.z * right.y, n.z * right.x - n.x * right.y);
    // Вплотную к борту отражение почти не смещаем, чтобы оно не отрывалось от корпуса
    vec2 shift = -tilt * (.001 + near) * distortionScale * mix(.12, 1., smoothstep(0., 4., d));
    vec2 uv = mirrorCoord.xy / mirrorCoord.w;
    vec3 mirror = vec3(0.);
    for (int i = -1; i <= 1; i++) mirror += texture2D(mirrorSampler, uv + shift * (1. + float(i) * .2) + vec2(0., float(i) * near * .06)).rgb;
    mirror *= mix(.5, 1., smoothstep(0., .9, d)) / 3.;

    float facing = max(dot(view, n), 0.);
    float fresnel = .02 + .98 * pow(1. - facing, 5.);
    float shade = getShadowMask();
    vec3 col = mix((diffuse * .3 + facing * waterColor) * shade, mirror + specular * shade, fresnel);

    if (d < 7.) {
      vec2 drift = p - away * t * .05;
      drift += (vec2(noise(p * 1.1 + t * .12), noise(p * 1.1 + 31. - t * .1)) - .5) * 1.1;
      float fine = froth(drift * 5.);
      // Плотный бурун у самого борта, шире там, где волна набежала
      float width = .2 + .6 * patchy + 1.8 * max(surge.x, 0.);
      float surf = 1. - smoothstep(0., width, d + (fine - .5) * .25);
      // Дальше старая пена тянется рваными прядями
      float strand = 1. - abs(2. * froth(drift * 1.5 + 3.) - 1.);
      float old = smoothstep(.74, .97, strand) * smoothstep(.3, .55, fine) * exp(-max(d, 0.) / 2.6) * smoothstep(.2, .55, noise(p * .4 - t * .04));
      float foam = surf * smoothstep(.62 - surf * .5, .95 - surf * .5, fine + .12) + old * .8;
      // Вблизи пена зернистая
      float grain = froth(drift * 23.);
      foam *= mix(.45, 1.05, smoothstep(.25, .6, grain));
      // Пузыри вблизи, вдали они мельче пикселя
      vec2 b = bubbles((p - away * t * .05) * 13.);
      float size13 = .1 + .24 * b.y * b.y;
      float soft = .035 + fwidth(b.x);
      float bubble = (smoothstep(soft, 0., abs(b.x - size13)) * .7 + .3 * step(b.x, size13)) * step(.55, b.y) * exp(-max(d, 0.) / 1.6) * smoothstep(.42, .62, noise(p * 1.7 + 7.)) * smoothstep(.6, .2, soft);
      col = mix(col, foamColor * mix(.55, 1., shade), clamp(foam + bubble * .6, 0., .9));
    }
    gl_FragColor = vec4(col, 1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`

/** Море: зеркало берём из Water.js, волны, прибой у борта и пена свои */
export function createWater(waves: Texture) {
  // Сетка сгущается к яхте: у борта шаг около полуметра, у горизонта сотни метров
  const plane = new PlaneGeometry(2, 2, 280, 280)
  const pos = plane.attributes.position
  const spread = (u: number) => 70 * u + 3930 * u ** 13
  for (let i = 0; i < pos.count; i++) pos.setXY(i, spread(pos.getX(i)), spread(pos.getY(i)))
  plane.computeBoundingSphere()

  const water = new Water(plane, { textureWidth: 768, textureHeight: 768, waterNormals: waves, distortionScale: 3.2, clipBias: 0.02 })
  water.rotation.x = -Math.PI / 2
  water.position.y = -SINK
  const m = water.material as ShaderMaterial
  m.vertexShader = vertexShader
  m.fragmentShader = fragmentShader
  Object.assign(m.uniforms, { t: { value: 0 }, field: { value: hullField() }, foamColor: { value: new Color() } })
  m.uniforms.size.value = 4
  // Без мип-уровней сжатые волной отражения превращаются в тонкие яркие контуры
  const mirror = m.uniforms.mirrorSampler.value as Texture
  mirror.generateMipmaps = true
  mirror.minFilter = LinearMipmapLinearFilter
  return water
}
