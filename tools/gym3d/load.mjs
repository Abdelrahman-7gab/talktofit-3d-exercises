/** Loads the builders of gym3d in node, without a browser. GYM3D is the folder of a checkout. */
import { createServer } from 'vite'
import { createRequire } from 'node:module'
import path from 'node:path'

const three = path.resolve(path.dirname(createRequire(import.meta.url).resolve('three')), '..')
/** Labels and logos are painted on a canvas. Nobody looks at them here. */
const ctx = new Proxy({}, { get: (_, k) => (k === 'measureText' ? () => ({ width: 10, actualBoundingBoxAscent: 8, actualBoundingBoxDescent: 2 }) : k === 'createImageData' || k === 'getImageData' ? (w, h, a, b) => ({ data: new Uint8ClampedArray(4 * (a ? a * b : w * h)), width: a ?? w, height: b ?? h }) : k.toString().startsWith('create') ? () => ({ addColorStop() {} }) : () => {}), set: () => true })
globalThis.document ??= { createElement: () => ({ width: 1, height: 1, style: {}, getContext: () => ctx }), createElementNS: () => ({ style: {}, addEventListener() {}, removeEventListener() {} }) }
globalThis.window ??= globalThis

/** `edits`: { piece: [[from, to], ...] } changes the source of a piece where it is loaded. The checkout stays as it is. */
const edit = (edits) => ({ name: 'edit', enforce: 'pre', transform(code, id) {
  const piece = Object.keys(edits).find((name) => id.endsWith(`/src/assets/${name}/index.js`))
  return piece && edits[piece].reduce((s, [from, to]) => { if (s.split(from).length !== 2) throw new Error(`${piece}: not there once: ${from}`); return s.replace(from, () => to) }, code)
} })

export async function gym3d(edits = {}, root = process.env.GYM3D) {
  const server = await createServer({ root, configFile: false, plugins: [edit(edits)], logLevel: 'error', server: { middlewareMode: true, watch: null, hmr: false, ws: false }, appType: 'custom', optimizeDeps: { noDiscovery: true, include: [] }, resolve: { alias: [{ find: /^three\/addons\/(.*)$/, replacement: `${three}/examples/jsm/$1` }, { find: /^three$/, replacement: `${three}/build/three.module.js` }] }, ssr: { noExternal: true } })
  return { load: (file) => server.ssrLoadModule(file), close: () => server.close() }
}
