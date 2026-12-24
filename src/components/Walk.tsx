import { lazy } from 'react'
import { canRender3d } from '../utils/canRender3d.ts'
import ScrollScene from './ScrollScene.tsx'

const Deck = lazy(() => import('../scene/Deck.tsx'))

const poster = { src: './img/walk.webp', alt: 'Вид с купальной платформы на кормовую палубу Meridian 42' }
const lines = [
  { from: 0, to: 0.08, title: 'Пройдите от кормы к мостику', text: canRender3d() ? 'Прокрутка ведёт по палубам. Потяните картинку, чтобы осмотреться.' : 'По двум палубам, от купальной платформы до штурвала.' },
  { from: 0.22, to: 0.33, title: 'Кормовая палуба', text: 'Диван, два кресла и низкий стол. За стеклом начинается салон.' },
  { from: 0.58, to: 0.74, title: 'Верхняя палуба', text: 'Боковой проход ведёт вдоль салона к двери мостика.' },
  { from: 0.93, to: 1.01, title: 'Мостик', text: 'Два кресла, четыре экрана и обзор на весь нос.' },
]

export default function Walk() {
  return <ScrollScene id="walk" className="walk" poster={poster} Scene={Deck} lines={lines} />
}
