import { lazy, Suspense, useState } from 'react'
import { hulls, times, woods, type Choice } from '../data/options.ts'
import { canRender3d } from '../utils/canRender3d.ts'
import { useScrollScene } from '../utils/useScrollScene.ts'
import Fallback from './Fallback.tsx'

const Studio = lazy(() => import('../scene/Studio.tsx'))

const groups = [
  { key: 'hull', title: 'Корпус', options: hulls },
  { key: 'wood', title: 'Палуба', options: woods },
  { key: 'time', title: 'Время суток', options: times },
] as const

export default function Configurator({ choice, onChange }: { choice: Choice; onChange: (c: Choice) => void }) {
  const { section, visible, near } = useScrollScene<HTMLElement>()
  const [live] = useState(canRender3d)
  const [ready, setReady] = useState(false)

  return (
    <section id="config" ref={section} className="config">
      <div className="config-view">
        <img className="poster" src="./img/config.webp" alt="Meridian 42 днём, вид с носа" loading="lazy" />
        {live && near && (
          <Fallback>
            <Suspense fallback={null}>
              <div className={ready ? 'canvas on' : 'canvas'} aria-hidden="true">
                <Studio choice={choice} active={visible} onReady={() => setReady(true)} />
              </div>
            </Suspense>
          </Fallback>
        )}
        <div className="config-title">
          <h2>Выберите цвет, дерево и свет</h2>
          {live && <p>Яхту можно повернуть: потяните её вбок.</p>}
        </div>
        <a className="btn" href="#meeting">Обсудить этот вариант</a>
      </div>
      <div className="config-bar">
        {groups.map((g) => (
          <fieldset key={g.key}>
            <legend>{g.title}</legend>
            {g.options.map((o) => (
              <label key={o.id}>
                <input type="radio" name={g.key} checked={choice[g.key].id === o.id} onChange={() => onChange({ ...choice, [g.key]: o })} />
                <i style={{ background: o.swatch }} />
                <span>{o.name}</span>
              </label>
            ))}
          </fieldset>
        ))}
      </div>
    </section>
  )
}
