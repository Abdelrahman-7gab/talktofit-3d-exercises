import needs from './gear.json'

/** What can be ticked, with the keys of gear.json (written by tools/gear.py). */
export const GEAR: [key: string, label: string][] = [
  ['dumbbell', 'Dumbbells'], ['barbell', 'Barbell and plates'], ['ez', 'EZ bar'], ['trapbar', 'Trap bar'], ['kettlebell', 'Kettlebell'], ['plate', 'Weight plate'],
  ['bench', 'Bench'], ['rack', 'Squat rack'], ['box', 'Box or step'], ['pullup', 'Pull-up bar'], ['dips', 'Dip bars'], ['band', 'Resistance band'],
  ['suspension', 'Suspension trainer'], ['ball', 'Exercise or medicine ball'], ['landmine', 'Landmine'], ['cable', 'Cable machine'], ['smith', 'Smith machine'],
  ['machine', 'Weight machines'], ['cardio', 'Cardio machines'], ['pool', 'Swimming pool'], ['other', 'Other (rope, roller, sliders, sled)'],
]

const NEEDS: Record<string, string[] | undefined> = needs

export interface Gear {
  /** Hide what cannot be done with `have`. */
  on: boolean
  have: string[]
}

export const canDo = (id: string, gear: Gear) => !gear.on || (NEEDS[id] ?? []).every((key) => gear.have.includes(key))

const KEY = 'gear'

function saved(): Gear {
  try {
    const { on, have } = JSON.parse(localStorage.getItem(KEY) ?? '') as Gear
    if (Array.isArray(have)) return { on: Boolean(on), have }
  } catch {
    // Nothing saved yet, or storage is blocked.
  }
  return { on: false, have: [] }
}

/** Fills the dialog with the checkboxes. `changed` is called now and after every tick. */
export function gearPicker(dialog: HTMLDialogElement, changed: (gear: Gear) => void) {
  const gear = saved()
  dialog.innerHTML = `<header><h2>My gear</h2><button data-close>Done</button></header>
    <label><input type="checkbox" name="on"> <b>Only show exercises I can do</b></label>
    <p>Exercises that need no gear always show.</p>
    <div class="gear">${GEAR.map(([key, label]) => `<label><input type="checkbox" value="${key}"> ${label}</label>`).join('')}</div>`
  const on = dialog.querySelector<HTMLInputElement>('[name=on]')!
  const boxes = [...dialog.querySelectorAll<HTMLInputElement>('.gear input')]
  on.checked = gear.on
  for (const box of boxes) box.checked = gear.have.includes(box.value)
  dialog.querySelector<HTMLElement>('[data-close]')!.onclick = () => dialog.close()
  dialog.onchange = (e) => {
    // Ticking a piece of gear also switches the filter on.
    if (e.target !== on) on.checked = true
    gear.on = on.checked
    gear.have = boxes.filter((b) => b.checked).map((b) => b.value)
    try {
      localStorage.setItem(KEY, JSON.stringify(gear))
    } catch {
      // The choice then lasts until the page is closed.
    }
    changed(gear)
  }
  changed(gear)
}
