import { useState } from 'react'
import Configurator from './components/Configurator.tsx'
import Footer from './components/Footer.tsx'
import Header from './components/Header.tsx'
import Hero from './components/Hero.tsx'
import Layers from './components/Layers.tsx'
import Meeting from './components/Meeting.tsx'
import Model from './components/Model.tsx'
import Walk from './components/Walk.tsx'
import Yard from './components/Yard.tsx'
import { initialChoice } from './data/options.ts'

export default function App() {
  const [choice, setChoice] = useState(initialChoice)

  return (
    <>
      <a className="skip" href="#yacht">К содержанию</a>
      <Header />
      <main>
        <Hero />
        <Model />
        <Layers />
        <Configurator choice={choice} onChange={setChoice} />
        <Walk />
        <Yard />
        <Meeting choice={choice} />
      </main>
      <Footer />
    </>
  )
}
