// A contact sheet for looking at clips: ?ids=a,b&sex=male&n=6&views=front,side&cols=10&label=0
import { ExercisePlayer } from './player'
const q = new URLSearchParams(location.search)
const canvas = document.getElementById('c') as HTMLCanvasElement
const [w, h] = (q.get('size') ?? '300x360').split('x').map(Number)
canvas.style.width = w + 'px'
canvas.style.height = h + 'px'
const VIEWS: Record<string, [number, number, number]> = {
  front: [0, 0.12, 1], side: [1, 0.1, 0], left: [-1, 0.1, 0], back: [0, 0.12, -1], angle: [0.8, 0.25, 1], top: [0, 1, 0.01], home: [0, 0, 0],
}
const catalog = await (await fetch('/catalog.json')).json()
const player = new ExercisePlayer(canvas, { data: '', background: 0xffffff })
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const p = player as any
// ?ids=..&wrong=1&across=2 shows every mistake next to the good form, at the moment where they differ most.
if (q.get('wrong')) {
  const jobs = q.get('ids')!.split(',')
  const sex = q.get('sex') ?? 'male'
  const across = Number(q.get('across') ?? 2)
  const most = Number(q.get('most') ?? 3)
  const sheet = document.createElement('canvas')
  sheet.width = w * 2 * most * across
  sheet.height = h * Math.ceil(jobs.length / across)
  sheet.style.display = 'block'
  const ctx = sheet.getContext('2d')!
  ctx.font = '11px Helvetica'
  for (const [j, id] of jobs.entries()) {
    const entry = catalog.find((e: { id: string }) => e.id === id)
    await player.load(id, sex as 'male', entry.muscles.map((m: { share: number }) => m.share))
    player.pause()
    p.resize()
    const { skin } = p.loaded
    const [x, y] = [(j % across) * w * 2 * most, Math.floor(j / across) * h]
    const real = entry.mistakes.filter((m: { id: string }) => m.id !== 'tempo')
    for (const [i, m] of real.entries()) {
      let [best, far] = [0, -1]
      for (let k = 0; k < 16; k++) {
        const f = Math.round((k * player.frames) / 16)
        skin.pose(f, { good: 1 })
        const a = skin.points.slice()
        skin.pose(f, { [m.id]: 1 })
        let d = 0
        for (let n = 0; n < a.length; n += 60) d = Math.max(d, Math.hypot(a[n] - skin.points[n], a[n + 1] - skin.points[n + 1], a[n + 2] - skin.points[n + 2]))
        if (d > far) [best, far] = [f, d]
      }
      for (const wrong of [false, true]) {
        p.mistake = m
        p.wrong = wrong
        p.change = null
        p.weights = { [wrong ? m.id : 'good']: 1 }
        p.clock = best
        p.repaint()
        p.draw()
        p.look(p.view(skin.clip.header.guides[m.id]))
        p.renderer.render(p.scene, p.camera)
        ctx.drawImage(canvas, x + (2 * i + Number(wrong)) * w, y, w, h)
      }
      ctx.fillText(`${i ? '' : id + ': '}${m.label} (${Math.round(100 * far)})`, x + 2 * i * w + 4, y + 11)
      ctx.strokeStyle = '#ddd'
      ctx.strokeRect(x + 2 * i * w, y, 2 * w, h)
    }
    p.mistake = null
    ctx.strokeStyle = '#555'
    ctx.strokeRect(x, y, w * 2 * most, h)
  }
  document.getElementById('out')!.append(sheet)
} else
// ?ids=..&shots=home:0,home:.5,side:.5&across=2 puts every exercise in one row of small pictures.
if (q.get('shots')) {
  const shots = q.get('shots')!.split(',').map((x) => x.split(':') as [string, string])
  const jobs = q.get('ids')!.split(',').flatMap((id) => (q.get('sex') ?? 'male').split(',').map((sex) => [id, sex]))
  const across = Number(q.get('across') ?? 2)
  const sheet = document.createElement('canvas')
  sheet.width = w * shots.length * across
  sheet.height = h * Math.ceil(jobs.length / across)
  sheet.style.display = 'block'
  const ctx = sheet.getContext('2d')!
  ctx.font = '11px Helvetica'
  for (const [j, [id, sex]] of jobs.entries()) {
    await player.load(id, sex as 'male', catalog.find((e: { id: string }) => e.id === id)?.muscles.map((m: { share: number }) => m.share) ?? [])
    player.pause()
    p.resize()
    const [x, y] = [(j % across) * w * shots.length, Math.floor(j / across) * h]
    shots.forEach(([view, f], i) => {
      // times=.1,.4 gives every exercise its own moment.
      player.seek(Math.round(Number(q.get('times')?.split(',')[j] ?? f) * player.frames))
      const camera = p.loaded.skin.clip.header.camera
      const zoom = Number(q.get('zoom') ?? 1.05)
      p.look(p.view({ ...camera, height: camera.height / zoom, width: camera.width / zoom, from: view === 'home' ? camera.from : VIEWS[view] }))
      p.renderer.render(p.scene, p.camera)
      ctx.drawImage(canvas, x + i * w, y, w, h)
    })
    ctx.fillText(`${id} ${sex[0]}`, x + 4, y + 11)
    ctx.strokeStyle = '#ccc'
    ctx.strokeRect(x, y, w * shots.length, h)
  }
  document.getElementById('out')!.append(sheet)
} else for (const id of q.get('ids')!.split(',')) for (const sex of (q.get('sex') ?? 'male').split(',')) {
  const muscles = catalog.find((e: { id: string }) => e.id === id)?.muscles.map((m: { share: number }) => m.share) ?? []
  await player.load(id, sex as 'male', muscles)
  player.pause()
  p.resize()
  const n = Number(q.get('n') ?? 6)
  const frames = q.get('frames')?.split(',').map(Number) ?? Array.from({ length: n }, (_, i) => Math.round((i * player.frames) / n))
  const views = (q.get('views') ?? 'front,side').split(',')
  const sheet = document.createElement('canvas')
  const cols = Number(q.get('cols') ?? frames.length)
  const lines = Math.ceil(frames.length / cols)
  sheet.width = w * cols
  sheet.height = h * lines * views.length
  const ctx = sheet.getContext('2d')!
  views.forEach((view, v) => frames.forEach((f, i) => {
    const [row, col] = [v * lines + Math.floor(i / cols), i % cols]
    player.seek(f)
    const camera = p.loaded.skin.clip.header.camera
    const zoom = Number(q.get('zoom') ?? 1)
    const center = q.get('at')?.split(',').map(Number) ?? camera.center
    p.look(p.view({ ...camera, center, height: camera.height / zoom, width: camera.width / zoom, from: view === 'home' ? camera.from : VIEWS[view] }))
    p.renderer.render(p.scene, p.camera)
    ctx.drawImage(canvas, col * w, row * h, w, h)
    if (q.get('label') !== '0') ctx.fillText(`${id} ${sex} ${view} ${f}`, col * w + 6, row * h + 14)
  }))
  sheet.style.display = 'block'
  document.getElementById('out')!.append(sheet)
}
document.title = 'done'
