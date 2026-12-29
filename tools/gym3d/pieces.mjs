/** What is taken from gym3d, and how it is set up. sweep: { name: [setter, from, to] }, plates: { mount: [kg, ...] } */
const [FRAME, STEEL, DARK, PAD, BLACK] = [0xb4bbbf, 0xd4dcde, 0x3a4048, 0x2b2f36, 0x24282c]
export const COLORS = {
  frame: FRAME, arm: FRAME, metal: STEEL, hardware: STEEL, sheaves: DARK, stainless: STEEL, shaft: STEEL, sleeves: STEEL, bushing: STEEL, bearing: STEEL, track: STEEL, roller: DARK, chain: 0x8d969b,
  upholstery: PAD, foam: PAD, seat: PAD, rubber: BLACK, plastic: BLACK, grip: DARK, grips: BLACK, handle: BLACK, stack: 0x2f353b, labels: 0xe9e9e4, accent: DARK, shroud: 0x4a5259, cable: BLACK,
  plate: 0x2b3036, insert: STEEL, numbers: 0xc9d0d4, heads: 0x24282c, inserts: STEEL, body: 0x3a4048, housing: 0x3a4048, mesh: 0x596167, screen: 0x1b2024, placard: 0x4a5259, belt: BLACK, skirt: DARK, fan: STEEL, cage: DARK,
  crank: STEEL, pedal: BLACK, peg: STEEL, cover: 0x3a4048, step: 0x4a5259, tread: BLACK, console: DARK, keys: 0x8d969b, estop: 0xc2553f, signal: 0xc2553f, led: 0x6fa8c9, wood: 0xc9a67b, selector: 0xc2553f, liner: BLACK, latch: STEEL,
}
/** Changes to the source of a piece, for what no setting reaches: { piece: [[from, to], ...] } */
export const EDITS = {
  // The plate horns were on a bar behind the neck, and the plates went through the arms. Now each horn is on a bracket that hangs down
  // from the end of the side rail of the sled, level with the shoulder and head pads, so the plates run behind the arms, next to the rails.
  'hack-squat': [
    ['horn = { u: - 0.065, n: 0.16,', 'horn = { u: 0.10, n: - 0.05,'],
    ["sb.add( 'frame', boxAt( x, HN.u, ( SD.n1 + HN.n - HN.barR * 0.5 ) / 2, 0.044, 0.05, HN.n - HN.barR * 0.5 - SD.n1, 0.0015 ) );", `{
      const r = 0.04, face = D.shaft.x + SD.w / 2, gap = 0.022, thick = HN.collarX - face - gap;
      const sh = new THREE.Shape(); sh.moveTo( HN.u + r, SD.n1 - 0.008 ); sh.lineTo( HN.u - r, SD.n1 - 0.008 ); sh.lineTo( HN.u - r, HN.n ); sh.absarc( HN.u, HN.n, r, Math.PI, 2 * Math.PI, false ); sh.closePath();
      const g = G.createPlateGeometry( sh, { thickness: thick, bevel: 0.0015, bevelSegments: 2, curveSegments: 20 } );
      sb.add( 'frame', g.applyMatrix4( new THREE.Matrix4().makeBasis( Y, Z, X ) ).translate( s * ( HN.collarX - thick / 2 ), 0, 0 ) );
      sb.add( 'frame', boxAt( s * ( face + gap / 2 ), HN.u, sideNc, gap + 0.004, 2 * r - 0.01, SD.h - 0.02, 0.001 ) ); // clear of the bolts on the rail bed below
    }`],
    ["sb.add( 'frame', cylY( HN.barR, 2 * HN.collarX, { seg: 40, chamfer: 0.0015 } ), alongAxis( V( - HN.collarX, HN.u, HN.n ), X, Y ) );", ''],
  ],
}
export const PIECES = {
  'lat-pulldown': { move: { 'seat pad': [0, -.05, 0] }, sweep: { pull: ['setPull', 0, 1] } },
  'cable-column': { scale: 0.86, set: { setSelectedPlate: 9 }, sweep: { pull: ['setPull', 0, 1], height: ['setCarriageHeight', 1, 15], yaw: ['setPullDirection', -90, 90] } },
  'smith-machine': { set: { setStopPosition: 0, setBarRotation: 'free' }, sweep: { height: ['setBarHeight', 0, 1] }, plates: { left: [20], right: [20] } },
  'leg-press-45': { set: { setHandles: 'released' }, sweep: { sled: ['setSledTravel', 0, 1] }, plates: { 'sled-1': [20], 'sled-2': [20], 'sled-3': [20], 'sled-4': [20] } },
  'hack-squat': { set: { setHandles: 'released' }, sweep: { sled: ['setSledTravel', 0, 1] }, plates: { 'sled-1': [20], 'sled-2': [20] } },
  'pendulum-squat': { sweep: { swing: ['setSwing', 0, 1] }, plates: { 'carriage-left': [20], 'carriage-right': [20] } },
  'leg-extension': { move: { 'back pad': [0, 0, .028] }, set: { setBackPad: 1, setAnklePad: 5 }, sweep: { move: ['setExtension', 0, 1] } },
  'seated-leg-curl': { set: { setBackPad: 1, setAnklePad: 2, setThighPad: 3 }, sweep: { move: ['setCurl', 0, 1] } },
  'lying-leg-curl': { set: { setAnklePad: 1 }, sweep: { move: ['setCurl', 0, 1] } },
  'shoulder-press': { sweep: { move: ['setPress', 0, 1] } },
  'iso-shoulder-press': { move: { seat: [0, -.04, 0] }, sweep: { left: ['setArmLeft', 0, 1], right: ['setArmRight', 0, 1] }, plates: { 'arm-left': [20], 'arm-right': [20] } },
  'iso-bench-press': { move: { seat: [0, -.10, 0] }, set: { setSeatHeight: 0 }, sweep: { left: ['setArmLeft', 0, 1], right: ['setArmRight', 0, 1] }, plates: { 'arm-left': [20], 'arm-right': [20] } },
  'iso-incline-press': { move: { seat: [0, -.08, 0] }, set: { setSeatHeight: 0 }, sweep: { left: ['setArmLeft', 0, 1], right: ['setArmRight', 0, 1] }, plates: { 'arm-left': [20], 'arm-right': [20] } },
  'iso-decline-press': { move: { seat: [0, -.16, 0] }, sweep: { left: ['setArmLeft', 0, 1], right: ['setArmRight', 0, 1] }, plates: { 'arm-left': [20], 'arm-right': [20] } },
  'iso-row': { set: { setSeatHeight: 0 }, sweep: { left: ['setArmLeft', 0, 1], right: ['setArmRight', 0, 1] }, plates: { 'arm-left': [20], 'arm-right': [20] } },
  'iso-high-row': { sweep: { left: ['setArmLeft', 0, 1], right: ['setArmRight', 0, 1] }, plates: { 'arm-left': [20], 'arm-right': [20] } },
  'iso-front-pulldown': { set: { setSeatHeight: 0, setThighPad: 2 }, sweep: { left: ['setArmLeft', 0, 1], right: ['setArmRight', 0, 1] }, plates: { 'arm-left': [20], 'arm-right': [20] } },
  'biceps-curl': { set: { setSeatPosition: 10, setHandleAngle: 55 }, sweep: { move: ['setCurl', 0, 1] } },
  'triceps-extension': { move: { seat: [0, 0, -.055] }, set: { setSeatPosition: 11, setHandleAngle: 22 }, sweep: { move: ['setExtension', 0, 1] } },
  'ab-crunch': { sweep: { move: ['setCrunch', 0, 1] } },
  'rower': { sweep: { stroke: ['setStroke', 0, 1] }, drop: ['chain', /chain/i, /flywheel spin/], still: [/fly|sprocket|fan/i] },
  'air-bike': { set: { setSeatHeight: 3 }, sweep: { crank: ['setCrank', 0, 1] }, still: [/fan|wheel/i] },
  'stair-climber': { sweep: { stairs: ['setStairPhase', 0, 1] } },
  'treadmill': { sweep: { incline: ['setIncline', 0, 15] } },
  'landmine': { sweep: { pitch: ['setPitch', 0, 1] } },
  ...Object.fromEntries([0, 15, 30, 45, 60, 75].map((a) => [`bench-${a}`, { from: 'adjustable-bench', options: { backAngle: a, seatAngle: a === 0 ? 0 : a < 40 ? 15 : 15 } }])),
  'olympic-flat-bench': {}, 'olympic-incline-bench': {}, 'olympic-decline-bench': {}, 'military-bench': {}, 'preacher-curl-bench': { scale: 0.88, set: { setSeatPosition: 12 } }, 'ab-bench': {}, 'power-rack': {},
  // Held things. `held` moves the point between the hands to 0, and nothing but the mesh is written.
  'bar-empty': { from: 'olympic-barbell', held: [0, 0.034, 0], share: 0.16 },
  'bar': { from: 'olympic-barbell', held: [0, 0.034, 0], plates: { left: [20], right: [20] }, share: 0.16 },
  'bar-heavy': { from: 'olympic-barbell', held: [0, 0.034, 0], plates: { left: [20, 20], right: [20, 20] }, share: 0.16 },
  'bar-light': { from: 'olympic-barbell', held: [0, 0.034, 0], plates: { left: [10], right: [10] }, share: 0.16 },
  'bar-small': { from: 'olympic-barbell', held: [0, 0.034, 0], plates: { left: [5], right: [5] }, share: 0.16 },
  'ez': { from: 'ez-curl-bar', held: [0, 0.0375, 0.015], plates: { left: [10], right: [10] }, share: 0.16 },
  'trapbar': { from: 'trap-bar', held: [0, 0.223, 0], plates: { left: [20], right: [20] }, share: 0.16 },
  'dumbbell': { from: 'dumbbells', held: 'mid', options: { weight: 10, units: 'kg' }, share: 0.3 },
  'dumbbell-small': { from: 'dumbbells', held: 'mid', options: { weight: 5, units: 'kg' }, share: 0.3 },
  'dumbbell-big': { from: 'dumbbells', held: 'mid', options: { weight: 25, units: 'kg' }, share: 0.3 },
  'kettlebell': { from: 'kettlebells', held: [0, 0.2635, 0], options: { weight: 24, style: 'black', bodyColor: 'black' }, share: 0.2 },
  'plate': { from: 'iron-plates', held: 'mid', options: { weight: 15, units: 'kg' }, share: 0.25 },
}
