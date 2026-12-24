import { lazy } from 'react'
import { starts3d } from '../utils/canRender3d.ts'
import ScrollScene from './ScrollScene.tsx'

const Deck = lazy(() => import('../scene/Deck.tsx'))

const lines = [
  { from: 0, to: 0.08, title: 'Пройдите от кормы к мостику', text: starts3d() ? 'Прокрутка ведёт по палубам. Потяните картинку, чтобы осмотреться.' : 'По двум палубам, от купальной платформы до штурвала.', still: 'walk', alt: 'Вид с воды на купальную платформу и кормовую палубу' },
  { from: 0.22, to: 0.33, title: 'Кормовая палуба', text: 'Диван, два кресла и низкий стол. За стеклом начинается салон.', still: 'aft', alt: 'Кормовая палуба: кресла, лестница наверх и салон за стеклом' },
  { from: 0.58, to: 0.74, title: 'Верхняя палуба', text: 'Боковой проход ведёт вдоль салона к двери мостика.', still: 'upper', alt: 'Боковой проход верхней палубы вдоль остекления салона' },
  { from: 0.93, to: 1.01, title: 'Мостик', text: 'Два кресла, четыре экрана и обзор на весь нос.', still: 'bridge', alt: 'Штурвал и экраны мостика, за стеклом нос яхты' },
]

export default function Walk() {
  return <ScrollScene id="walk" className="walk" Scene={Deck} lines={lines} />
}
