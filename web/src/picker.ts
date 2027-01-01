/** Every muscle name of catalog.json, by body part, with a plain label. */
export const GROUPS: Record<string, [muscle: string, label: string][]> = {
  'Chest and abdomen': [['Chest', 'Chest (pectorals)'], ['Core', 'Abs (core)'], ['Obliques', 'Side abs (obliques)']],
  Shoulders: [['Front Delts', 'Front shoulder'], ['Side Delts', 'Side shoulder'], ['Rear Delts', 'Rear shoulder']],
  Arms: [['Biceps', 'Biceps'], ['Triceps', 'Triceps'], ['Forearms', 'Forearms']],
  'Neck and back': [['Neck', 'Neck'], ['Traps', 'Traps'], ['Upper Back', 'Upper back'], ['Lats', 'Lats'], ['Lower Back', 'Lower back']],
  Hips: [['Glutes', 'Glutes'], ['Hip Flexors', 'Hip flexors'], ['Abductors', 'Outer hip (abductors)']],
  Legs: [['Quads', 'Quads'], ['Hamstrings', 'Hamstrings'], ['Adductors', 'Inner thigh (adductors)'], ['Calves', 'Calves'], ['Tibialis', 'Shin (tibialis)']],
}

// Areas of one half of a 200 × 420 figure; the other half is its mirror image.
const FRONT: [string, string][] = [
  ['Neck', 'M90 50H100V68H92Z'],
  ['Traps', 'M91 60V70H70Q84 67 91 60Z'],
  ['Front Delts', 'M70 72Q60 74 60 94L74 90L80 73Z'],
  ['Side Delts', 'M68 72Q48 76 50 102L59 98Q58 76 68 72Z'],
  ['Chest', 'M99 74H82Q70 90 68 100Q78 122 99 114Z'],
  ['Biceps', 'M51 104L68 98Q68 130 59 148L45 143Z'],
  ['Forearms', 'M44 148L58 153L42 214L31 210Z'],
  ['Core', 'M99 119H83V195L99 208Z'],
  ['Obliques', 'M80 119L70 112L75 182L80 188Z'],
  ['Hip Flexors', 'M80 193L96 210L91 224L77 202Z'],
  ['Abductors', 'M73 190L75 205L69 236L66 224Z'],
  ['Adductors', 'M99 214V288L91 252L93 226Z'],
  ['Quads', 'M75 210L89 228L89 296H76Q65 254 75 210Z'],
  ['Tibialis', 'M77 318H87L85 386H80Z'],
]
const BACK: [string, string][] = [
  ['Neck', 'M90 50H100V64H91Z'],
  ['Traps', 'M99 66H91Q84 74 68 74L85 86L99 130Z'],
  ['Rear Delts', 'M68 77Q58 80 60 100L80 90Z'],
  ['Side Delts', 'M65 74Q48 78 50 104L57 100Q55 82 65 74Z'],
  ['Upper Back', 'M82 90L64 101L72 122L95 126Z'],
  ['Triceps', 'M52 106L68 102Q68 132 59 148L45 143Z'],
  ['Forearms', 'M44 148L58 153L42 214L31 210Z'],
  ['Lats', 'M72 126L96 130L94 162L78 176Q70 152 72 126Z'],
  ['Lower Back', 'M99 138V190H83L81 178L96 164Z'],
  ['Abductors', 'M80 180L86 193L72 208L75 186Z'],
  ['Glutes', 'M99 194H88L71 212Q70 240 99 236Z'],
  ['Hamstrings', 'M71 242L96 242L90 300H76Q68 272 71 242Z'],
  ['Adductors', 'M99 242V270L93 288Z'],
  ['Calves', 'M76 314Q92 310 89 340L85 366H79Q70 334 76 314Z'],
]
const OUTLINE =
  'M100 48H90V62Q84 70 66 72Q48 78 48 104L42 144L28 210Q22 232 34 234Q44 232 44 214L62 154L70 114L74 160L72 190Q60 240 74 298L74 316Q68 346 78 392L72 410H92L90 390Q94 340 91 312L96 270L100 232Z'

const mirrored = (d: string) => `<path d="${d}"/><path d="${d}" transform="matrix(-1 0 0 1 200 0)"/>`

function figure(title: string, areas: [string, string][]) {
  const label = new Map(Object.values(GROUPS).flat())
  return `<figure><svg viewBox="0 0 200 420" role="group" aria-label="${title} of the body">
    <g class="outline">${mirrored(OUTLINE)}<ellipse cx="100" cy="30" rx="17" ry="22"/></g>
    ${areas.map(([name, d]) => `<g class="area" data-muscle="${name}" role="button" tabindex="0" aria-label="${label.get(name)}"><title>${label.get(name)}</title>${mirrored(d)}</g>`).join('')}
  </svg><figcaption>${title}</figcaption></figure>`
}

/**
 * Fills the dialog with the body picture and the muscles per group. Any number of muscles can be chosen, and an exercise has to work all of them.
 * `chosen` belongs to the caller, `changed` is called after every choice in the dialog, `done` when it closes.
 * Returns a function that shows a choice made elsewhere.
 */
export function picker(dialog: HTMLDialogElement, count: (muscle: string) => number, chosen: Set<string>, changed: () => void, done: () => void) {
  dialog.innerHTML = `<header><h2>Pick muscles</h2><div><button data-clear>Clear</button> <button data-close>Show exercises</button></div></header>
    <div class="picker"><div class="figures">${figure('Front', FRONT)}${figure('Back', BACK)}</div>
    <div class="groups">${Object.entries(GROUPS)
      .map(([group, muscles]) => `<section><h3>${group}</h3><div class="chips">${muscles.map(([name, label]) => `<button data-muscle="${name}">${label} <small>${count(name)}</small></button>`).join('')}</div></section>`)
      .join('')}</div></div>`
  const all = () => dialog.querySelectorAll<HTMLElement>('[data-muscle]')
  const press = () => {
    for (const e of all()) e.setAttribute('aria-pressed', String(chosen.has(e.dataset.muscle!)))
  }
  press()
  const choose = (target: EventTarget | null) => {
    const hit = (target as Element).closest<HTMLElement | SVGElement>('[data-muscle], [data-clear], [data-close]')
    if (!hit) return
    if (hit.dataset.close !== undefined) return dialog.close()
    const name = hit.dataset.muscle
    if (!name) chosen.clear()
    else if (!chosen.delete(name)) chosen.add(name)
    press()
    changed()
  }
  // Pointing at a muscle lights it up in the picture and in the list.
  const light = (target: EventTarget) => {
    const name = (target as Element).closest<HTMLElement>('[data-muscle]')?.dataset.muscle
    for (const e of all()) e.classList.toggle('lit', e.dataset.muscle === name)
  }
  dialog.onclick = (e) => choose(e.target)
  dialog.onpointerover = (e) => light(e.target!)
  dialog.addEventListener('focusin', (e) => light(e.target!))
  dialog.addEventListener('close', done)
  // The buttons answer Enter and Space by themselves, the areas of the picture do not.
  dialog.onkeydown = (e) => {
    if ((e.key === 'Enter' || e.key === ' ') && (e.target as Element).matches('.area')) {
      e.preventDefault()
      choose(e.target)
    }
  }
  return press
}
