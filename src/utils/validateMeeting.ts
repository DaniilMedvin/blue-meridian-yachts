export function validateMeeting(name: string, contact: string) {
  const errors: { name?: string; contact?: string } = {}
  if (name.trim().length < 2) errors.name = 'Напишите, как к вам обращаться.'
  const c = contact.trim()
  const isEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(c)
  const digits = c.replace(/\D/g, '').length
  const isPhone = /^[+\d\s().-]+$/.test(c) && digits >= 10 && digits <= 15
  if (!isEmail && !isPhone) errors.contact = 'Нужен телефон с кодом или почта, например name@mail.com.'
  return errors
}
