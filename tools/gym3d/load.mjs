/** Loads the builders of gym3d in node, without a browser. GYM3D is the folder of a checkout. */
import { createServer } from 'vite'
import { createRequire } from 'node:module'
import path from 'node:path'

const three = path.resolve(path.dirname(createRequire(import.meta.url).resolve('three')), '..')
/** Labels and logos are painted on a canvas. Nobody looks at them here. */
const ctx = new Proxy({}, { get: (_, k) => (k === 'measureText' ? () => ({ width: 10, actualBoundingBoxAscent: 8, actualBoundingBoxDescent: 2 }) : k === 'createImageData' || k === 'getImageData' ? (w, h, a, b) => ({ data: new Uint8ClampedArray(4 * (a ? a * b : w * h)), width: a ?? w, height: b ?? h }) : k.toString().startsWith('create') ? () => ({ addColorStop() {} }) : () => {}), set: () => true })
globalThis.document ??= { createElement: () => ({ width: 1, height: 1, style: {}, getContext: () => ctx }), createElementNS: () => ({ style: {}, addEventListener() {}, removeEventListener() {} }) }
globalThis.window ??= globalThis

export async function gym3d(root = process.env.GYM3D) {
  const server = await createServer({ root, configFile: false, logLevel: 'error', server: { middlewareMode: true, watch: null, hmr: false, ws: false }, appType: 'custom', optimizeDeps: { noDiscovery: true, include: [] }, resolve: { alias: [{ find: /^three\/addons\/(.*)$/, replacement: `${three}/examples/jsm/$1` }, { find: /^three$/, replacement: `${three}/build/three.module.js` }] }, ssr: { noExternal: true } })
  return { load: (file) => server.ssrLoadModule(file), close: () => server.close() }
}
