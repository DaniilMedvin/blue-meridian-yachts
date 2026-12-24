import assert from 'node:assert/strict'
import { test } from 'node:test'
import { at, progressOf } from './timeline.ts'

test('progressOf держится в пределах 0..1', () => {
  assert.equal(progressOf(100, 3000, 1000), 0)
  assert.equal(progressOf(-1000, 3000, 1000), 0.5)
  assert.equal(progressOf(-9000, 3000, 1000), 1)
  assert.equal(progressOf(0, 800, 800), 0)
})

test('at интерполирует между ключами и держит края', () => {
  const keys = [[0, 0, 10], [0.5, 10, 20], [1, 10, 0]]
  assert.deepEqual(at(keys, -1), [0, 10])
  assert.deepEqual(at(keys, 0.25), [5, 15])
  assert.deepEqual(at(keys, 0.75), [10, 10])
  assert.deepEqual(at(keys, 2), [10, 0])
})
