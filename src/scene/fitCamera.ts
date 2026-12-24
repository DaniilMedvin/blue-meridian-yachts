import { MathUtils, type PerspectiveCamera } from 'three'

export const FOV = 29

/** На узком экране держит горизонтальный охват и возвращает, во сколько раз отъехать. */
export function fitCamera(cam: PerspectiveCamera, aspect: number) {
  const base = Math.tan(MathUtils.degToRad(FOV / 2))
  const wide = Math.max(1, 1.6 / aspect)
  cam.fov = Math.min(52, 2 * MathUtils.radToDeg(Math.atan(base * wide)))
  cam.updateProjectionMatrix()
  return Math.max(1, (wide * base) / Math.tan(MathUtils.degToRad(cam.fov / 2)))
}
