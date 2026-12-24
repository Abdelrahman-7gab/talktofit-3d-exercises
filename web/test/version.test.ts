import { expect, it } from 'vitest'
import { nextVersion } from '../../tools/release/version.mjs'

it.each([
  [undefined, ['feat: first'], '2.0.0'],
  ['v1.2.3', [], '1.2.3'],
  ['v1.2.3', ['fix: a small thing (#9)'], '1.2.4'],
  ['v1.2.3', ['docs: words', 'feat(player): speed (#10)', 'fix: it'], '1.3.0'],
  ['v1.2.3', ['feat: a', 'refactor(api)!: b'], '2.0.0'],
  ['v1.9.9', ['Something without a type'], '1.9.10'],
])('after %s, %j makes %s', (last, titles, version) => expect(nextVersion(last, titles)).toBe(version))
