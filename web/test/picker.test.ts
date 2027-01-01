import { readFileSync } from 'node:fs'
import { expect, test } from 'vitest'
import { GROUPS } from '../src/picker'

test('every muscle of the catalogue is in exactly one group', () => {
  const all = JSON.parse(readFileSync(new URL('../../data/catalog.json', import.meta.url), 'utf8')) as { muscles: { name: string }[] }[]
  const used = new Set(all.flatMap((e) => e.muscles.map((m) => m.name)))
  expect(Object.values(GROUPS).flat().map(([name]) => name).sort()).toEqual([...used].sort())
})
