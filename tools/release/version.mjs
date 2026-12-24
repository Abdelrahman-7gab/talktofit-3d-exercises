// Prints the version of the release that is being made. It looks at the last tag (v1.2.3) and at the commits
// since then. A merged pull request is one commit, and its title is the first line.
import { execFileSync } from 'node:child_process'
import process from 'node:process'
import { pathToFileURL } from 'node:url'

/** @param {string | undefined} last @param {string[]} titles */
export function nextVersion(last, titles) {
  if (!last) return '2.0.0' // the exercises were made again from scratch, and the history starts here
  const [major, minor, patch] = last.replace(/^v/, '').split('.').map(Number)
  if (!titles.length) return `${major}.${minor}.${patch}`
  if (titles.some((title) => /^\w+(\(.+?\))?!:/.test(title))) return `${major + 1}.0.0`
  if (titles.some((title) => /^feat(\(.+?\))?:/.test(title))) return `${major}.${minor + 1}.0`
  return `${major}.${minor}.${patch + 1}`
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const git = (...args) => execFileSync('git', args, { encoding: 'utf8' }).trim()
  const last = git('tag', '--list', 'v*', '--merged', 'HEAD', '--sort=-v:refname').split('\n')[0]
  const titles = last ? git('log', '--first-parent', '--format=%s', `${last}..HEAD`).split('\n').filter(Boolean) : []
  process.stdout.write(`${nextVersion(last, titles)}\n`)
}
