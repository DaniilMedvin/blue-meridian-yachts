/** Доля прокрутки закреплённого блока: 0 — верх блока у верха экрана, 1 — низ у низа. */
export function progressOf(top: number, height: number, viewport: number) {
  const track = height - viewport
  return track > 0 ? Math.min(1, Math.max(0, -top / track)) : 0
}

/** Плавная интерполяция ключей [момент, ...значения]. */
export function at(keys: number[][], p: number) {
  const i = keys.findIndex((k) => k[0] >= p)
  if (i === 0) return keys[0].slice(1)
  if (i < 0) return keys[keys.length - 1].slice(1)
  const [a, b] = [keys[i - 1], keys[i]]
  const t = (p - a[0]) / (b[0] - a[0])
  return a.slice(1).map((v, k) => v + (b[k + 1] - v) * t)
}
