import { useEffect, useRef, useState } from 'react'
import { progressOf } from './timeline.ts'

/** Прокрутка закреплённого блока: доля пути, виден ли он и пора ли грузить его сцену. */
export function useScrollScene<T extends HTMLElement>(onProgress?: (p: number) => void) {
  const section = useRef<T>(null)
  const progress = useRef(0)
  const notify = useRef(onProgress)
  const [visible, setVisible] = useState(false)
  const [near, setNear] = useState(false)

  useEffect(() => {
    notify.current = onProgress
  })

  useEffect(() => {
    const update = () => {
      const r = section.current!.getBoundingClientRect()
      progress.current = progressOf(r.top, r.height, innerHeight)
      notify.current?.(progress.current)
      setVisible(r.bottom > 0 && r.top < innerHeight)
      if (r.top < innerHeight * 2) setNear(true)
    }
    update()
    addEventListener('scroll', update, { passive: true })
    addEventListener('resize', update)
    return () => {
      removeEventListener('scroll', update)
      removeEventListener('resize', update)
    }
  }, [])

  return { section, progress, visible, near }
}
