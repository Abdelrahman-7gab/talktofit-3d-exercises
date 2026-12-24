import js from '@eslint/js'
import tseslint from 'typescript-eslint'

const node = Object.fromEntries(['Buffer', 'URL', 'console', 'process'].map((name) => [name, 'readonly']))

export default tseslint.config(
  { ignores: ['web/dist', '.build'] },
  js.configs.recommended,
  tseslint.configs.recommended,
  { files: ['tools/**'], languageOptions: { globals: node } },
)
