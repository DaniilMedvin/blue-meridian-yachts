import { Suspense, useState, type ComponentType, type RefObject } from 'react'
import { canRender3d } from '../utils/canRender3d.ts'
import { useScrollScene } from '../utils/useScrollScene.ts'
import Fallback from './Fallback.tsx'

type Props = {
  id: string
  className: string
  poster: { src: string; alt: string; eager?: boolean }
  Scene: ComponentType<{ progress: RefObject<number>; active: boolean; onReady: () => void }>
  /** Первая строка первого блока становится h1 */
  main?: boolean
  lines: { from: number; to: number; title: string; text: string }[]
}

/** Закреплённая 3D-сцена, которую ведёт прокрутка, с подписями поверх. */
export default function ScrollScene({ id, className, poster, Scene, main, lines }: Props) {
  const [line, setLine] = useState(0)
  const { section, progress, visible, near } = useScrollScene<HTMLElement>((p) => setLine(lines.findIndex((l) => p >= l.from && p < l.to)))
  const [live] = useState(canRender3d)
  const [ready, setReady] = useState(false)

  return (
    <section id={id} ref={section} className={live ? `${className} live` : className}>
      <div className="stage">
        <img className="poster" src={poster.src} alt={poster.alt} fetchPriority={poster.eager ? 'high' : 'auto'} loading={poster.eager ? 'eager' : 'lazy'} />
        {live && near && (
          <Fallback>
            <Suspense fallback={null}>
              <div className={ready ? 'canvas on' : 'canvas'} aria-hidden="true">
                <Scene progress={progress} active={visible} onReady={() => setReady(true)} />
              </div>
            </Suspense>
          </Fallback>
        )}
        {lines.map((l, i) => {
          const Title = main && !i ? 'h1' : 'h2'
          return (
            <div key={l.title} className={!live || i === line ? 'line on' : 'line'}>
              <Title>{l.title}</Title>
              <p>{l.text}</p>
            </div>
          )
        })}
      </div>
    </section>
  )
}
