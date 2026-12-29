/**
 * Turns pieces of gym3d (MIT, https://github.com/devteamdrew/gym3d) into meshes for the player.
 * GYM3D=<checkout> node tools/gym3d/export.mjs [piece ...]
 *
 * A piece is split into groups that move as one. Every control in `sweep` is moved from its start to its end in STEPS steps,
 * and the places of the groups are written to motions/gym/<piece>.info.json, next to the corners of the cables and the pads and handles.
 * The meshes go to data/equipment/gym-<piece>[-<group>].
 */
import { mkdirSync, writeFileSync } from 'node:fs'
import { MeshoptSimplifier } from 'meshoptimizer'
import { gym3d } from './load.mjs'
import { PIECES, COLORS, EDITS } from './pieces.mjs'

const STEPS = 24
const out = new URL('../../data/equipment/', import.meta.url).pathname
const places_ = new URL('../../motions/gym/', import.meta.url).pathname
for (const f of [out, places_]) mkdirSync(f, { recursive: true })
const g = await gym3d(EDITS)
const { ASSETS } = await g.load('/src/assets/index.js')
const plates = await g.load('/src/assets/_shared/plate-loading.js')
const byId = Object.fromEntries((Array.isArray(ASSETS) ? ASSETS : Object.values(ASSETS)).map((a) => [a.id ?? a.meta?.id, a]))
await MeshoptSimplifier.ready
const want = process.argv.slice(2)

const apply = (m, x, y, z) => [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]]
function times(a, b) {
  const r = new Float64Array(16)
  for (let c = 0; c < 4; c++) for (let i = 0; i < 4; i++) for (let k = 0; k < 4; k++) r[4 * c + i] += a[4 * k + i] * b[4 * c + k]
  return r
}
/** Inverse of a rigid transform. */
function back(m) {
  const r = new Float64Array(16)
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) r[4 * i + j] = m[4 * j + i]
  for (let i = 0; i < 3; i++) r[12 + i] = -(m[4 * i] * m[12] + m[4 * i + 1] * m[13] + m[4 * i + 2] * m[14])
  r[15] = 1
  return r
}
const near = (a, b, eps = 2e-5) => a.every((v, i) => Math.abs(v - b[i]) < eps)

/** Fewer triangles, and normals that keep edges sharper than 40 degrees. */
function slim(points, tris, error, share) {
  const key = new Map(); const pos = []; const remap = new Uint32Array(points.length / 3)
  for (let i = 0; i < remap.length; i++) {
    const k = `${Math.round(points[3 * i] * 2e4)},${Math.round(points[3 * i + 1] * 2e4)},${Math.round(points[3 * i + 2] * 2e4)}`
    let v = key.get(k)
    if (v === undefined) { v = pos.length / 3; key.set(k, v); pos.push(points[3 * i], points[3 * i + 1], points[3 * i + 2]) }
    remap[i] = v
  }
  let index = []
  for (let i = 0; i < tris.length; i += 3) { const [a, b, c] = [remap[tris[i]], remap[tris[i + 1]], remap[tris[i + 2]]]; if (a !== b && b !== c && a !== c) index.push(a, b, c) }
  index = new Uint32Array(index)
  const P = new Float32Array(pos)
  if (index.length > 60) [index] = MeshoptSimplifier.simplify(index, P, 3, Math.max(36, 3 * Math.round((index.length * share) / 3)), error, ['ErrorAbsolute'])
  const n = index.length / 3; const N = new Float64Array(index.length); const at = Array.from({ length: P.length / 3 }, () => [])
  for (let t = 0; t < n; t++) {
    const [a, b, c] = [3 * index[3 * t], 3 * index[3 * t + 1], 3 * index[3 * t + 2]]
    const u = [P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2]]; const v = [P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]]
    N[3 * t] = u[1] * v[2] - u[2] * v[1]; N[3 * t + 1] = u[2] * v[0] - u[0] * v[2]; N[3 * t + 2] = u[0] * v[1] - u[1] * v[0]
    for (let k = 0; k < 3; k++) at[index[3 * t + k]].push(t)
  }
  const len = (t) => Math.hypot(N[3 * t], N[3 * t + 1], N[3 * t + 2]) || 1e-12
  const verts = []; const normals = []; const tri = []; const seen = new Map()
  for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) {
    const v = index[3 * t + k]; let [x, y, z] = [0, 0, 0]
    for (const s of at[v]) if ((N[3 * s] * N[3 * t] + N[3 * s + 1] * N[3 * t + 1] + N[3 * s + 2] * N[3 * t + 2]) / len(s) / len(t) > 0.766) { x += N[3 * s]; y += N[3 * s + 1]; z += N[3 * s + 2] }
    const l = Math.hypot(x, y, z) || 1; const q = `${v},${Math.round((40 * x) / l)},${Math.round((40 * y) / l)},${Math.round((40 * z) / l)}`
    let id = seen.get(q)
    if (id === undefined) { id = verts.length / 3; seen.set(q, id); verts.push(P[3 * v], P[3 * v + 1], P[3 * v + 2]); normals.push(x / l, y / l, z / l) }
    tri.push(id)
  }
  return { verts, normals, tri }
}

function save(name, colours) {
  const V = []; const N = []; const I = []; const counts = []; const colors = []
  for (const [color, m] of colours) { const base = V.length / 3; for (const v of m.verts) V.push(v); for (const v of m.normals) N.push(v); for (const i of m.tri) I.push(base + i); counts.push(m.tri.length); colors.push(color) }
  if (V.length / 3 > 65535) throw new Error(`${name}: ${V.length / 3} vertices`)
  const layout = {}; const chunks = []; let at = 0
  for (const [key, a] of [['positions', new Float32Array(V)], ['normals', new Float32Array(N)], ['indices', new Uint16Array(I)]]) { const b = Buffer.from(a.buffer); layout[key] = [at, b.length]; chunks.push(b); at += b.length; if (at % 4) { chunks.push(Buffer.alloc(4 - (at % 4))); at += 4 - (at % 4) } }
  writeFileSync(`${out}${name}.bin`, Buffer.concat(chunks)); writeFileSync(`${out}${name}.json`, JSON.stringify({ layout, counts, colors }))
  return I.length / 3
}

/** Longest, middle and shortest direction of a cloud of triangles, its middle, and half its size along them. */
function shape(P, tris) {
  let area = 0; const c = [0, 0, 0]; const C = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]; const list = []
  for (let t = 0; t < tris.length; t += 3) {
    const [p, q, r] = [P[tris[t]], P[tris[t + 1]], P[tris[t + 2]]]; const u = q.map((v, i) => v - p[i]); const w = r.map((v, i) => v - p[i])
    const a = Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]); const m = p.map((v, i) => (v + q[i] + r[i]) / 3); list.push([a, m]); area += a; m.forEach((v, i) => (c[i] += a * v))
  }
  c.forEach((v, i) => (c[i] = v / area))
  for (const [a, m] of list) for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) C[i][j] += (a * (m[i] - c[i]) * (m[j] - c[j])) / area
  const E = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
  for (let k = 0; k < 40; k++) for (const [i, j] of [[0, 1], [0, 2], [1, 2]]) {
    if (Math.abs(C[i][j]) < 1e-14) continue
    const th = 0.5 * Math.atan2(2 * C[i][j], C[j][j] - C[i][i]); const [co, si] = [Math.cos(th), Math.sin(th)]
    for (let r = 0; r < 3; r++) { const [x, y] = [C[r][i], C[r][j]]; C[r][i] = co * x - si * y; C[r][j] = si * x + co * y }
    for (let r = 0; r < 3; r++) { const [x, y] = [C[i][r], C[j][r]]; C[i][r] = co * x - si * y; C[j][r] = si * x + co * y }
    for (let r = 0; r < 3; r++) { const [x, y] = [E[r][i], E[r][j]]; E[r][i] = co * x - si * y; E[r][j] = si * x + co * y }
  }
  const ids = new Set(tris); const axes = [0, 1, 2].map((i) => [E[0][i], E[1][i], E[2][i]])
  const boxed = axes.map((e) => { let [lo, hi] = [9, -9]; for (const i of ids) { const d = P[i][0] * e[0] + P[i][1] * e[1] + P[i][2] * e[2]; lo = Math.min(lo, d); hi = Math.max(hi, d) } return { e, lo, hi, half: (hi - lo) / 2 } }).sort((x, y) => y.half - x.half)
  const mid = [0, 1, 2].map((i) => boxed.reduce((v, b) => v + (b.e[i] * (b.lo + b.hi)) / 2, 0)); const r = (v) => Math.round(1e4 * v) / 1e4
  return { mid: mid.map(r), axes: boxed.map((b) => b.e.map(r)), half: boxed.map((b) => r(b.half)), area: r(area / 2) }
}
/** Separate bodies of one mesh. */
function bodies(P, idx) {
  const at = new Map(); const id = P.map((p) => { const k = p.map((v) => Math.round(v * 5e3)).join(); if (!at.has(k)) at.set(k, at.size); return at.get(k) })
  const up = Array.from({ length: at.size }, (_, i) => i); const find = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i }
  for (let t = 0; t < idx.length; t += 3) { const a = find(id[idx[t]]); for (const k of [1, 2]) up[find(id[idx[t + k]])] = a }
  const sets = new Map(); for (let t = 0; t < idx.length; t += 3) { const r = find(id[idx[t]]); if (!sets.has(r)) sets.set(r, []); sets.get(r).push(idx[t], idx[t + 1], idx[t + 2]) }
  return [...sets.values()]
}
const ONE = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
const TOUCH = /upholstery|grip|foam|handle|seat|pedal|peg|step|tread|rubber/

for (const [name, spec] of Object.entries(PIECES)) {
  if (want.length && !want.includes(name)) continue
  const root = byId[spec.from ?? name].build(spec.options ?? {}); const u = root.userData
  const loads = Object.entries(spec.plates ?? {}).map(([mount, weights]) => [(u.plateMounts?.() ?? plates.mountsOf(root)).find((m) => m.name === mount), weights, mount])
  for (const [m, weights, mount] of loads) { const r = plates.loadPlates(m, weights, { units: 'kg', material: spec.rubber ?? 'rubber' }); if (!r.ok) console.log(name, mount, 'plates refused', plates.mountsOf(root).map((q) => q.name).join()) }
  for (const [set, v] of Object.entries(spec.set ?? {})) u[set](v)
  for (const [part, [x, y, z]] of Object.entries(spec.move ?? {})) { const o = root.getObjectByName(part); o.position.set(o.position.x + x, o.position.y + y, o.position.z + z) }      // further than the pin holes go
  root.updateMatrixWorld(true)
  const out_ = (m) => (spec.drop ?? []).some((d) => (d instanceof RegExp ? d.test(m.name) : d === m.userData.finishSlot))
  const cables = []; const items = []; const size = spec.scale ?? 1
  root.traverse((m) => {
    let shown = true; for (let p = m; p; p = p.parent) shown &&= p.visible
    if (!m.isMesh || !shown || out_(m)) return
    if (m.geometry.attributes.cableT) { cables.push(m); return }
    const copies = m.isInstancedMesh ? m.count : 1; const ranges = m.userData.stackRanges ?? [null]
    for (let j = 0; j < copies; j++) for (const r of ranges) items.push({ m, j: m.isInstancedMesh ? j : -1, r, still: (spec.still ?? []).some((d) => d.test(m.name)) })
  })
  const place = ({ m, j, r }) => {
    let M = Float64Array.from(m.matrixWorld.elements); if (j >= 0) M = times(M, m.instanceMatrix.array.subarray(16 * j, 16 * j + 16))
    if (r) { const T = Float64Array.from(ONE); T[13] = m.geometry.attributes.position.getY(r.start) - m.userData.baseY[r.start]; M = times(M, T) }
    return M
  }
  const baseY = (it, k) => (it.r ? it.m.userData.baseY[k] : it.m.geometry.attributes.position.getY(k))
  const rings = (m) => { const p = m.geometry.attributes.position; const list = []; const st = m.geometry.attributes.cableST; let s = 1; while (Math.abs(st.getX(s) - st.getX(0)) < 1e-9 && s < 64) s++; for (let r = 0; r + s <= p.count; r += s) { const c = [0, 0, 0]; for (let j = 0; j < s - 1; j++) { c[0] += p.getX(r + j) / (s - 1); c[1] += p.getY(r + j) / (s - 1); c[2] += p.getZ(r + j) / (s - 1) } list.push(apply(m.matrixWorld.elements, ...c).map((v) => v * size)) } return list }
  const rest = items.map(place); const restCable = cables.map(rings); const sweeps = {}
  for (const [key, [setter, from, to]] of Object.entries(spec.sweep ?? {})) {
    const places = items.map(() => []); const lines = cables.map(() => [])
    for (let s = 0; s <= STEPS; s++) { u[setter](from + ((to - from) * s) / STEPS); root.updateMatrixWorld(true); items.forEach((it, i) => places[i].push(it.still ? rest[i] : place(it))); cables.forEach((m, i) => lines[i].push(rings(m))) }
    u[setter](spec.set?.[setter] ?? spec.start ?? from); root.updateMatrixWorld(true); sweeps[key] = { places, lines }
  }
  // What makes the same movement in every sweep belongs together. The matrix is that from the rest place.
  const groups = []; if (spec.held) spec.whole = true
  items.forEach((it, i) => {
    const inv = back(rest[i]); const move = Object.values(sweeps).flatMap(({ places }) => places[i].map((p) => times(p, inv)))
    let grp = spec.whole ? groups[0] : groups.find((q) => q.move.every((a, k) => near(a, move[k])))
    if (!grp) groups.push((grp = { move, items: [] }))
    grp.items.push(i)
  })
  const still = (q) => q.move.every((m) => near(m, ONE)); groups.sort((a, b) => Number(still(b)) - Number(still(a)))
  if (spec.held) {
    const colours = new Map(); const lo = [9, 9, 9]; const hi = [-9, -9, -9]
    for (const [i, it] of items.entries()) { const p = it.m.geometry.attributes.position; const all = it.m.geometry.index?.array ?? Uint32Array.from({ length: p.count }, (_, j) => j); const color = spec.colors?.[it.m.userData.finishSlot] ?? COLORS[it.m.userData.finishSlot] ?? COLORS.frame; if (!colours.has(color)) colours.set(color, { points: [], tris: [] }); const c = colours.get(color); const base = c.points.length / 3; for (let j = 0; j < p.count; j++) { const q = apply(rest[i], p.getX(j), p.getY(j), p.getZ(j)); c.points.push(...q); for (let e = 0; e < 3; e++) { lo[e] = Math.min(lo[e], q[e]); hi[e] = Math.max(hi[e], q[e]) } } for (const j of all) c.tris.push(base + j) }
    const mid = spec.held === 'mid' ? lo.map((v, e) => (v + hi[e]) / 2) : spec.held
    const n = save(`gym-held-${name}`, [...colours].map(([c, m]) => [c, slim(m.points.map((v, j) => v - mid[j % 3]), m.tris, spec.error ?? 0.0015, spec.share ?? 0.07)]))
    console.log('held', name, 'triangles', n, 'size', lo.map((v, e) => (hi[e] - v).toFixed(3)).join(' '), 'from', lo.map((v, e) => (v - mid[e]).toFixed(3)).join(' ')); continue
  }
  const info = { size: null, groups: [], cables: [], sweeps: {}, spots: [] }; let total = 0; const low = [9, 9, 9]; const high = [-9, -9, -9]
  groups.forEach((grp, k) => {
    const colours = new Map(); const lo = [9, 9, 9]; const hi = [-9, -9, -9]
    for (const i of grp.items) {
      const it = items[i]; const { m, r } = it; const g_ = m.geometry; const p = g_.attributes.position; const all = g_.index?.array ?? Uint32Array.from({ length: p.count }, (_, j) => j); const slot = m.userData.finishSlot ?? 'frame'
      const color = spec.colors?.[slot] ?? COLORS[slot] ?? COLORS.frame; if (!colours.has(color)) colours.set(color, { points: [], tris: [] }); const c = colours.get(color); const base = c.points.length / 3
      const [a, b] = r ? [r.start, r.end] : [0, p.count]; const P = []
      for (let j = a; j < b; j++) { const q = apply(rest[i], p.getX(j), baseY(it, j), p.getZ(j)).map((v) => v * size); P.push(q); c.points.push(...q); for (let e = 0; e < 3; e++) { lo[e] = Math.min(lo[e], q[e]); hi[e] = Math.max(hi[e], q[e]) } }
      const idx = []; for (let t = 0; t < all.length; t += 3) if (all[t] >= a && all[t] < b) idx.push(all[t] - a, all[t + 1] - a, all[t + 2] - a)
      for (const j of idx) c.tris.push(base + j)
      if (TOUCH.test(slot) && (it.j < 1 || !it.still)) for (const set of bodies(P, idx)) { const s = shape(P, set); if (s.area > (spec.least ?? 0.004)) info.spots.push({ name: m.name, slot, group: k, ...s }) }
    }
    const id = `gym-${name}${k ? `-${k}` : ''}`; const n = save(id, [...colours].map(([c, m]) => [c, slim(m.points, m.tris, spec.error ?? 0.002, spec.share ?? 0.07)])); total += n
    for (let e = 0; e < 3; e++) { low[e] = Math.min(low[e], lo[e]); high[e] = Math.max(high[e], hi[e]) }
    info.groups.push({ mesh: id, box: [lo, hi].map((v) => v.map((x) => Math.round(1e4 * x) / 1e4)), still: still(grp), names: [...new Set(grp.items.map((i) => items[i].m.name))].slice(0, 60) })
  })
  info.size = [low, high].map((v) => v.map((x) => Math.round(1e4 * x) / 1e4))
  Object.keys(sweeps).forEach((key, q) => { const s = q * (STEPS + 1); info.sweeps[key] = groups.map((g_) => g_.move.slice(s, s + STEPS + 1).map((m) => [0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14].map((j) => Math.round(1e6 * m[j] * (j > 11 ? size : 1)) / 1e6))) })
  // Cables: only their corners.
  cables.forEach((m, c) => {
    const all = Object.values(sweeps).flatMap(({ lines }) => lines[c]).concat([restCable[c]]); const base = restCable[c]
    const turns = (L, j) => { const [a, b, d] = [L[j - 1], L[j], L[j + 1]]; const u1 = b.map((v, k) => v - a[k]); const u2 = d.map((v, k) => v - b[k]); const l1 = Math.hypot(...u1); const l2 = Math.hypot(...u2); return l1 > 1e-5 && l2 > 1e-5 && (u1[0] * u2[0] + u1[1] * u2[1] + u1[2] * u2[2]) / l1 / l2 < 0.99999 }
    const pick = base.flatMap((_, j) => (j === 0 || j === base.length - 1 || all.some((L) => turns(L, j)) ? [j] : [])); const far = (i, j) => all.some((L) => Math.hypot(...L[i].map((v, k) => v - L[j][k])) > 0.05)
    const thin = pick.filter((_, j) => j === 0 || j === pick.length - 1 || j % 6 === 0 || far(pick[j], pick[j - 1]) || far(pick[j], pick[j + 1])); const r = (p) => p.map((v) => Math.round(1e4 * v) / 1e4)
    if (!/lanyard/.test(m.name)) info.cables.push({ name: m.name, rest: thin.map((j) => r(base[j])), sweeps: Object.fromEntries(Object.entries(sweeps).map(([k, { lines }]) => [k, lines[c].map((L) => thin.map((j) => r(L[j])))])) })
  })
  const walk = (o, path, depth) => { if (!o || depth > 4) return; if (o.isVector3) { info.marks[path] = o.toArray().map((x) => Math.round(1e4 * size * x) / 1e4); return } if (typeof o === 'object' && !o.isObject3D) for (const [k, v] of Object.entries(o)) walk(v, path ? `${path}.${k}` : k, depth + 1) }
  info.marks = {}; walk(u.anchors, '', 0)
  writeFileSync(`${places_}${name}.info.json`, JSON.stringify(info))
  console.log(name, 'triangles', total, 'groups', groups.length, 'moving', groups.filter((q) => !still(q)).length, 'cables', info.cables.map((c) => c.rest.length).join(','))
}
await g.close()
