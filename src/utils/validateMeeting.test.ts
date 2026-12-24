import assert from 'node:assert/strict'
import { test } from 'node:test'
import { validateMeeting } from './validateMeeting.ts'

test('принимает телефон или почту', () => {
  for (const c of ['+380 (67) 123-45-67', ' name@mail.com ', '0671234567']) assert.deepEqual(validateMeeting('Анна', c), {})
})

test('отклоняет пустое имя и неполный контакт', () => {
  assert.ok(validateMeeting(' ', 'name@mail.com').name)
  for (const c of ['', '12345', 'name@mail', 'позвоните 0671234567']) assert.ok(validateMeeting('Анна', c).contact, c)
})
