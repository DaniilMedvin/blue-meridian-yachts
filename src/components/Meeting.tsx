import { useRef, useState, type SubmitEvent } from 'react'
import type { Choice } from '../data/options.ts'
import { validateMeeting } from '../utils/validateMeeting.ts'

export default function Meeting({ choice }: { choice: Choice }) {
  const [name, setName] = useState('')
  const [contact, setContact] = useState('')
  const [checked, setChecked] = useState(false)
  const [accepted, setAccepted] = useState(false)
  const nameRef = useRef<HTMLInputElement>(null)
  const contactRef = useRef<HTMLInputElement>(null)

  // После первой отправки ошибки обновляются по мере ввода
  const errors = checked ? validateMeeting(name, contact) : {}

  function handleSubmit(event: SubmitEvent) {
    event.preventDefault()
    const found = validateMeeting(name, contact)
    setChecked(true)
    setAccepted(!found.name && !found.contact)
    if (found.name) nameRef.current?.focus()
    else if (found.contact) contactRef.current?.focus()
  }

  return (
    <section id="meeting" className="meeting">
      <div>
        <h2>Первая встреча с конструктором</h2>
        <p>Покажем чертежи и образцы дерева, обсудим планировку. Ваш вариант уже приложен к заявке.</p>
        <dl aria-label="Выбранный вариант">
          <div><dt>Корпус</dt><dd><i style={{ background: choice.hull.swatch }} />{choice.hull.name}</dd></div>
          <div><dt>Палуба</dt><dd><i style={{ background: choice.wood.swatch }} />{choice.wood.name}</dd></div>
          <div><dt>Время суток</dt><dd><i style={{ background: choice.time.swatch }} />{choice.time.name}</dd></div>
        </dl>
        <a className="change" href="#config">Изменить вариант</a>
      </div>
      <form noValidate onSubmit={handleSubmit} onChange={() => setAccepted(false)}>
        <label>
          Имя
          <input ref={nameRef} name="name" autoComplete="name" maxLength={100} value={name}
            onChange={(e) => setName(e.target.value)} aria-invalid={!!errors.name} aria-describedby="name-error" />
          <span className="err" id="name-error">{errors.name}</span>
        </label>
        <label>
          Телефон или почта
          <input ref={contactRef} name="contact" maxLength={120} value={contact}
            onChange={(e) => setContact(e.target.value)} aria-invalid={!!errors.contact} aria-describedby="contact-error" />
          <span className="err" id="contact-error">{errors.contact}</span>
        </label>
        <label>
          Что важно в яхте
          <textarea name="note" rows={3} maxLength={1000} />
        </label>
        <button className="btn">Запросить встречу</button>
        <p className="done" role="status">{accepted && 'Всё заполнено верно. Это демо-сайт, поэтому заявка никуда не отправлена.'}</p>
      </form>
    </section>
  )
}
