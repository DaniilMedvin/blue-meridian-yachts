import { lazy, Suspense, useState } from 'react'
import { hulls, initialChoice, times, woods, type Choice } from '../data/options.ts'
import { canRender3d, starts3d } from '../utils/canRender3d.ts'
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
  // offer — 3D не запущено, но его можно включить кнопкой
  const [mode, setMode] = useState<'stills' | 'offer' | 'live' | 'failed'>(() => (starts3d() ? 'live' : canRender3d() ? 'offer' : 'stills'))
  const [asked, setAsked] = useState(false)
  const [ready, setReady] = useState(false)
  const live = mode === 'live'
  // Если 3D запустилось само, кадр нужен только до его готовности
  const shown = live && !asked ? initialChoice : choice

  return (
    <section id="config" ref={section} className="config">
      <div className="config-view">
        <img
          className="poster"
          src={`./img/config/${shown.hull.id}-${shown.wood.id}-${shown.time.id}.webp`}
          alt={`Meridian 42, вид с носа. Корпус: ${shown.hull.name}, палуба: ${shown.wood.name}, время суток: ${shown.time.name}`}
          loading="lazy"
        />
        {live && near && (
          <Fallback onFail={() => setMode('failed')}>
            <Suspense fallback={null}>
              <div className={ready ? 'canvas on' : 'canvas'} aria-hidden="true">
                <Studio choice={choice} active={visible} onReady={() => setReady(true)} />
              </div>
            </Suspense>
          </Fallback>
        )}
        <div className="config-title">
          <h2>Выберите цвет, дерево и свет</h2>
          {live && ready && <p>Яхту можно повернуть: потяните её вбок.</p>}
        </div>
        {mode === 'offer' && <button type="button" className="to3d" onClick={() => { setAsked(true); setMode('live') }}>Посмотреть в 3D</button>}
        <p className="to3d-status" role="status">
          {asked && live && !ready && 'Загружаем 3D…'}
          {asked && mode === 'failed' && '3D не загрузилось, показываем готовые кадры.'}
        </p>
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
        <a className="btn" href="#meeting">Обсудить этот вариант</a>
      </div>
    </section>
  )
}
