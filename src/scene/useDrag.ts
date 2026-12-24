import { useThree } from '@react-three/fiber'
import { useEffect, useRef } from 'react'

/** Перетаскивание по сцене в долях её ширины. Вертикальный жест пальцем остаётся прокрутке страницы. */
export function useDrag(onDrag: (dx: number, dy: number) => void) {
  const gl = useThree((s) => s.gl)
  const handler = useRef(onDrag)
  useEffect(() => {
    handler.current = onDrag
  })

  useEffect(() => {
    const el = gl.domElement
    const down = (e: PointerEvent) => el.setPointerCapture(e.pointerId)
    const move = (e: PointerEvent) => {
      if (el.hasPointerCapture(e.pointerId)) handler.current(e.movementX / el.clientWidth, e.movementY / el.clientWidth)
    }
    el.addEventListener('pointerdown', down)
    el.addEventListener('pointermove', move)
    return () => {
      el.removeEventListener('pointerdown', down)
      el.removeEventListener('pointermove', move)
    }
  }, [gl])
}
