import { lazy, Suspense, useState } from 'react'
import { layers, type LayerId } from '../data/layers.ts'
import { starts3d } from '../utils/canRender3d.ts'
import { useScrollScene } from '../utils/useScrollScene.ts'
import Fallback from './Fallback.tsx'

const Exploded = lazy(() => import('../scene/Exploded.tsx'))

export default function Layers() {
  const { section, progress, visible, near } = useScrollScene<HTMLElement>()
  const [live] = useState(starts3d)
  const [ready, setReady] = useState(false)
  const [picked, setPicked] = useState<LayerId | null>(null)
  const pick = (id: LayerId) => setPicked((now) => (now === id ? null : id))

  return (
    <section id="layers" ref={section} className={live ? 'layers live' : 'layers'}>
      <div className="layers-stage">
        {(!live || !ready) && (
          <img
            className="layers-poster"
            src={`./img/layers/${(!live && picked) || 'all'}.webp`}
            alt={(!live && layers.find((l) => l.id === picked)?.name) || 'Яхта в разборе: палубы, каюты, каркас с двигателями и корпус'}
            width="1080"
            height="972"
            loading="lazy"
          />
        )}
        {live && near && (
          <Fallback>
            <Suspense fallback={null}>
              <div className={ready ? 'canvas on' : 'canvas'}>
                <Exploded progress={progress} active={visible} picked={picked} onPick={pick} onReady={() => setReady(true)} />
              </div>
            </Suspense>
          </Fallback>
        )}
        <div className="layers-panel">
          <h2>Из чего собрана яхта</h2>
          <ul>
            {layers.map((l) => (
              <li key={l.id} className={picked === l.id ? 'open' : undefined}>
                <button type="button" aria-expanded={picked === l.id} onClick={() => pick(l.id)}>{l.name}</button>
                <div><p>{l.text}</p></div>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  )
}
