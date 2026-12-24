/** Потянет ли устройство 3D вообще. */
export function canRender3d() {
  const nav = navigator as Navigator & { deviceMemory?: number; connection?: { saveData?: boolean } }
  if ((nav.deviceMemory ?? 8) < 4 || nav.connection?.saveData) return false
  const gl = document.createElement('canvas').getContext('webgl2')
  gl?.getExtension('WEBGL_lose_context')?.loseContext()
  return !!gl
}

/** Запускать ли 3D сразу. На телефоне и без анимации сначала показываем готовые кадры. */
export function starts3d() {
  if (matchMedia('(prefers-reduced-motion: reduce), (max-width: 600px), (max-height: 500px) and (pointer: coarse)').matches) return false
  return canRender3d()
}
