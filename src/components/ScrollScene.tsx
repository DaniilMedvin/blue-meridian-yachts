import { Suspense, useState, type ComponentType, type RefObject } from 'react'
import { starts3d } from '../utils/canRender3d.ts'
import { useScrollScene } from '../utils/useScrollScene.ts'
import Fallback from './Fallback.tsx'

type Line = {
  from: number
  to: number
  title: string
  text: string
  /** Готовый кадр img/<still>.webp и вертикальный img/<still>-m.webp для телефона */
  still: string
  alt: string
}

type Props = {
  id: string
  className: string
  Scene: ComponentType<{ progress: RefObject<number>; active: boolean; onReady: () => void }>
  /** Блок открывает страницу: первая строка становится h1, кадр грузится сразу */
  main?: boolean
  lines: Line[]
}

/** Сцена с подписями: 3D, которое ведёт прокрутка, или готовые кадры. */
export default function ScrollScene(props: Props) {
  const [live] = useState(starts3d)
  return live ? <Live {...props} /> : <Stills {...props} />
}

function Live({ id, className, Scene, main, lines }: Props) {
  const [line, setLine] = useState(0)
  const { section, progress, visible, near } = useScrollScene<HTMLElement>((p) => setLine(lines.findIndex((l) => p >= l.from && p < l.to)))
  const [ready, setReady] = useState(false)

  return (
    <section id={id} ref={section} className={`${className} live`}>
      <div className="stage">
        <img className="poster" src={`./img/${lines[0].still}.webp`} alt={lines[0].alt} fetchPriority={main ? 'high' : 'auto'} loading={main ? 'eager' : 'lazy'} />
        {near && (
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
            <div key={l.title} className={i === line ? 'line on' : 'line'}>
              <Title>{l.title}</Title>
              <p>{l.text}</p>
            </div>
          )
        })}
      </div>
    </section>
  )
}

function Stills({ id, className, main, lines }: Props) {
  return (
    <section id={id} className={`${className} stills`}>
      {lines.map((l, i) => {
        const Title = main && !i ? 'h1' : 'h2'
        const first = main && !i
        return (
          <div key={l.title} className="still">
            <picture>
              <source media="(max-width: 600px)" srcSet={`./img/${l.still}-m.webp`} />
              <img src={`./img/${l.still}.webp`} alt={l.alt} fetchPriority={first ? 'high' : 'auto'} loading={first ? 'eager' : 'lazy'} />
            </picture>
            <div className="line on">
              <Title>{l.title}</Title>
              <p>{l.text}</p>
            </div>
          </div>
        )
      })}
    </section>
  )
}
