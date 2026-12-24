export default function Header() {
  return (
    <header className="head">
      <a className="logo" href="#top" aria-label="Blue Meridian Yachts, в начало">
        <svg viewBox="10 26 226 114" aria-hidden="true">
          <circle cx="52" cy="46" r="19" fill="var(--brass)" />
          <path fill="currentColor" d="M92 30H128L160 56H78ZM70 63H169L196 86H50ZM12 94H234L112 138L30 126Z" />
        </svg>
        <span>BMY</span>
      </a>
      <nav aria-label="Разделы">
        <a className="head-link" href="#config">Конфигуратор</a>
        <a className="head-link" href="#meeting">Встреча</a>
      </nav>
    </header>
  )
}
