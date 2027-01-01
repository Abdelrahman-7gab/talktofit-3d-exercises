import { readFileSync } from 'node:fs'
import { expect, test } from 'vitest'
import { canDo, GEAR } from '../src/gear'
import needs from '../src/gear.json'

test('gear.json only names known exercises and gear', () => {
  const ids = (JSON.parse(readFileSync(new URL('../../data/catalog.json', import.meta.url), 'utf8')) as { id: string }[]).map((e) => e.id)
  for (const [id, keys] of Object.entries(needs)) {
    expect(ids).toContain(id)
    for (const key of keys) expect(GEAR.map(([k]) => k)).toContain(key)
  }
})

test('an exercise needs all of its gear', () => {
  const bench = 'barbell-bench-press'
  expect(canDo(bench, { on: false, have: [] })).toBe(true)
  expect(canDo(bench, { on: true, have: ['barbell', 'bench'] })).toBe(false)
  expect(canDo(bench, { on: true, have: ['barbell', 'bench', 'rack'] })).toBe(true)
  expect(canDo('push-up', { on: true, have: [] })).toBe(true)
})
