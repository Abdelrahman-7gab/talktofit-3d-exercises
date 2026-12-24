import { createHash } from 'node:crypto'
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { Asset, readClip, type Header, type RigHeader } from '../src/player/asset'
import { paintMuscles } from '../src/player/paint'
import { Skin } from '../src/player/skin'

const data = new URL('../../data/', import.meta.url)
const bytes = (path: string) => {
  const file = readFileSync(new URL(path, data))
  return file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength) as ArrayBuffer
}
const json = (path: string) => JSON.parse(readFileSync(new URL(path, data), 'utf8'))
const rigs = new Map<string, { asset: Asset<RigHeader>; hash: string }>()
function rig(name: string) {
  let entry = rigs.get(name)
  if (!entry) {
    const body = bytes(`rigs/${name}.bin`)
    const hash = createHash('sha256').update(new Uint8Array(body)).digest('hex')
    rigs.set(name, (entry = { asset: new Asset(json(`rigs/${name}.json`) as RigHeader, body), hash }))
  }
  return entry
}

interface Exercise {
  id: string
  frames: number
  fps: number
  muscles: { share: number }[]
  mistakes: { id: string; region: string }[]
}
const catalog: Exercise[] = json('catalog.json')

it('has one clip per exercise and body, and no others', () => {
  const expected = catalog.flatMap((e) => [`${e.id}-female.bin`, `${e.id}-male.bin`]).sort()
  expect(readdirSync(new URL('clips/', data)).filter((f) => f.endsWith('.bin')).sort()).toEqual(expected)
})

describe.each(['male', 'female'])('%s', (sex) => {
  it('plays every exercise and every mistake', { timeout: 600_000 }, () => {
    const problems: string[] = []
    for (const e of catalog) {
      try {
        const clip = readClip(bytes(`clips/${e.id}-${sex}.bin`))
        const h = clip.header
        const { asset, hash } = rig(h.rig)
        if (hash !== h.rigHash) throw new Error('was made for another rig')
        if (h.counts.length !== e.muscles.length + 1) throw new Error('has other muscles than the catalog')
        for (const name of [h.prop, h.stationary, ...(h.pieces ?? []).map((p) => p[0]), ...(h.rigid ?? [])]) {
          if (name && !existsSync(new URL(`equipment/${name}.bin`, data))) throw new Error(`needs ${name}`)
          if (name) new Asset(json(`equipment/${name}.json`) as Header, bytes(`equipment/${name}.bin`)).floats('positions')
        }
        const skin = new Skin(clip, asset)
        if (skin.frames !== e.frames || h.fps !== e.fps) throw new Error('has another length than the catalog')
        for (const { id } of e.mistakes) {
          if (!skin.modes.includes(id)) throw new Error(`cannot show ${id}`)
          if (!h.guides?.[id]) throw new Error(`has no view for ${id}`)
        }
        for (const mode of ['good', ...e.mistakes.map((m) => m.id)]) {
          skin.pose(Math.floor(skin.frames / 2), { [mode]: 1 })
          if (!skin.points.every((v) => Math.abs(v) < 6)) throw new Error(`falls apart in ${mode}`)
        }
      } catch (error) {
        problems.push(`${e.id}: ${(error as Error).message}`)
      }
    }
    expect(problems).toEqual([])
  })
})

it('keeps the body together while it changes form', () => {
  const clip = readClip(bytes('clips/barbell-bench-press-male.bin'))
  const skin = new Skin(clip, rig(clip.header.rig).asset)
  skin.pose(20, { good: 1 })
  const good = skin.points.slice()
  skin.pose(20, { good: 0.999, flare: 0.001 })
  const step = Math.max(...good.map((v, i) => Math.abs(v - skin.points[i])))
  expect(step).toBeGreaterThan(0)
  expect(step).toBeLessThan(0.002)
})

it('paints only the chosen muscle', () => {
  const clip = readClip(bytes('clips/barbell-bench-press-male.bin'))
  const skin = new Skin(clip, rig(clip.header.rig).asset)
  const sum = (w: Float32Array) => w.reduce((a, b) => a + b, 0)
  const all = sum(paintMuscles(skin, [0.8, 0.4, 0.4]))
  const chest = sum(paintMuscles(skin, [0.8, 0.4, 0.4], 1))
  expect(chest).toBeGreaterThan(0)
  expect(chest).toBeLessThan(all)
  expect(sum(paintMuscles(skin, [0, 0, 0]))).toBe(0)
})
