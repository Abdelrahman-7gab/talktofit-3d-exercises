import { readFileSync } from 'node:fs'
import * as THREE from 'three'
import { expect, it } from 'vitest'
import { Arrow, single } from '../src/player/arrow'
import { Asset, readClip, type RigHeader } from '../src/player/asset'
import { measure } from '../src/player/measure'
import { Skin } from '../src/player/skin'

const data = new URL('../../data/', import.meta.url)
const bytes = (path: string) => {
  const file = readFileSync(new URL(path, data))
  return file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength) as ArrayBuffer
}
const json = (path: string) => JSON.parse(readFileSync(new URL(path, data), 'utf8'))
interface Entry {
  id: string
  mistakes: { id: string; region: string; label: string }[]
}
const catalog: Entry[] = json('catalog.json')
const rigs = new Map<string, Asset<RigHeader>>()
function body(id: string, sex = 'male') {
  const clip = readClip(bytes(`clips/${id}-${sex}.bin`))
  const { rig } = clip.header
  if (!rigs.has(rig)) rigs.set(rig, new Asset(json(`rigs/${rig}.json`) as RigHeader, bytes(`rigs/${rig}.bin`)))
  return new Skin(clip, rigs.get(rig)!)
}
async function arrows(id: string, mistake: string, sex?: string) {
  const found = catalog.find((e) => e.id === id)!.mistakes.find((m) => m.id === mistake)!
  const moves = await measure(body(id, sex), found)
  return moves.map((m) => m.way.reduce((a, b) => (Math.hypot(...b) > Math.hypot(...a) ? b : a)))
}

it.each(['male', 'female'])('points from the wrong place to the right one (%s)', async (sex) => {
  const knees = await arrows('bodyweight-squat', 'knees', sex)
  expect(knees.map(([x]) => Math.sign(x)).sort()).toEqual([-1, 1])
  for (const [, y] of await arrows('push-up', 'sag', sex)) expect(y).toBeGreaterThan(0.03)
  for (const [, y] of await arrows('bodyweight-squat', 'heels', sex)) expect(y).toBeLessThan(-0.03)
  // The back of a bird dog is put right upwards, and that of a bridge downwards.
  for (const [, y] of await arrows('bird-dog', 'arch', sex)) expect(y).toBeGreaterThan(0)
  for (const [, y] of await arrows('glute-bridge', 'arch', sex)) expect(y).toBeLessThan(0)
})

it('turns smoothly and never points against the name of the mistake', { timeout: 120_000 }, async () => {
  const problems: string[] = []
  for (const e of catalog.filter((_, i) => i % 12 === 0)) {
    for (const mistake of e.mistakes.filter((m) => m.id !== 'tempo')) {
      for (const { way, size } of await measure(body(e.id), mistake)) {
        const seen = way.map((v) => Math.hypot(...v) > 0.3 * size)
        way.forEach((a, i) => {
          const j = (i + 1) % way.length
          const b = way[j]
          if (!a.every(Number.isFinite)) problems.push(`${e.id} ${mistake.id}: no number`)
          if (seen[i] && seen[j] && a.reduce((sum, v, c) => sum + v * b[c], 0) < 0.7 * Math.hypot(...a) * Math.hypot(...b)) problems.push(`${e.id} ${mistake.id}: whips round`)
          if (/too shallow|deep enough|too high/i.test(mistake.label) && a[1] > 0) problems.push(`${e.id} ${mistake.id}: points up`)
        })
      }
    }
  }
  expect(problems).toEqual([])
})

it('keeps one of two arrows on top of each other, and never hides the only one', () => {
  const arrow = (x: number, way: number) =>
    new Arrow({ to: Array(30).fill([x, 1, 0]), way: Array(30).fill([0, way, 0]), size: 0.1, bend: [0, 0, 0.01] }, 2)
  const seen = (ways: [number, number], look: THREE.Vector3) => {
    const pair = [arrow(-0.2, ways[0]), arrow(0.2, ways[1])]
    for (const a of pair) a.follow(0, 1)
    single(pair, look)
    return pair.map((a) => a.group.visible)
  }
  const [front, side] = [new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0)]
  expect(seen([0.1, 0.1], front)).toEqual([true, true])
  expect(seen([0.1, 0.1], side)).toEqual([false, true])
  // The near one has faded out: the far one stays.
  expect(seen([0.1, 0], side)).toEqual([true, false])
})

it('takes another look, also after it was made', () => {
  const move = { to: Array(30).fill([0, 1, 0]), way: Array(30).fill([0, 0.1, 0]), size: 0.1, bend: [0, 0, 0.01] }
  const colors = (a: Arrow) => a.group.children.map((mesh) => ((mesh as THREE.Mesh).material as THREE.MeshBasicMaterial).color.getHex())
  const arrow = new Arrow(move, 2)
  expect(colors(arrow)).toEqual([0x201a00, 0xffe500])
  arrow.dress({ color: '#ff8a00', edge: '#000000', opacity: 1 })
  expect(colors(arrow)).toEqual([0x000000, 0xff8a00])
})
