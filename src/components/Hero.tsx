import { lazy } from 'react'
import ScrollScene from './ScrollScene.tsx'

const Ocean = lazy(() => import('../scene/Ocean.tsx'))

const poster = { src: './img/dawn.webp', alt: 'Моторная яхта Meridian 42 на рассвете, вид с кормы', eager: true }
const lines = [
  { from: 0, to: 0.2, title: 'Моторные яхты на заказ', text: 'Строим несколько корпусов в год. Каждый начинается с разговора с будущим владельцем.' },
  { from: 0.36, to: 0.6, title: 'По борту проходит дуга меридиана', text: 'Латунная линия идёт от кормы к носу и повторяет изгиб борта.' },
  { from: 0.8, to: 1.01, title: 'Meridian 42', text: 'Три палубы, 42 метра, почти прямой нос.' },
]

export default function Hero() {
  return <ScrollScene id="top" className="hero" main poster={poster} Scene={Ocean} lines={lines} />
}
