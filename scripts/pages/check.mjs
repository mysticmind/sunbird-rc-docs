// Checks the commands on the pages, before every build, for problems the setup tests kept finding:
//
//   node scripts/pages/check.mjs
//
// It fails when:
//   - a shell block on a page (```bash, sh, shell or zsh) has a comment. Pasted into zsh, the macOS default, a comment
//     after a command is passed to it as arguments, and comment lines can redirect or open quotes. Put explanations
//     in the text around the block.
//   - a region of an example script that a page shows (<<< @/deploy/...#region) doesn't exist, or, for a shell
//     script, has a comment, for the same reason (comments outside the regions are fine; Python scripts may comment).
//   - a block starts a port-forward in the background (`port-forward ... &`) and uses it on a later line without
//     waiting for its port first (a loop that retries until the port answers): the next command can run before the
//     port-forward listens. A fixed `sleep` isn't enough: a slow machine can take longer.
//   - a shell block is written Postman-style: with {{variable}} placeholders (keep values in shell variables, as
//     the deploy/ scripts do: TOKEN=$(...), then "$TOKEN"), or as cURL and HTTPie tabs of the same request (show one
//     curl command). Path parameters like {id} in plain URLs are fine.
//   - a link to this repository's files ({{repo-url}}/..., {{repo-tree}}/..., {{repo-raw}}/...) points to a path that
//     doesn't exist, for example after a file or folder moves.
//   - an image or video on a page (/images/... or /media/...) isn't in public/: VitePress doesn't check these.
//   - a code block's closing fence has text after it on the same line (```  Then ...): Markdown doesn't close the
//     block there, so the rest of the page renders as code.
// Release notes (<product>/releases/) record what shipped and aren't checked.
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'

const ROOT = resolve(new URL('../..', import.meta.url).pathname)
const SKIP = new Set(['node_modules', '.vitepress', 'public', 'deploy', 'testing', 'scripts', 'openapi', '.git'])
const SHELL = new Set(['bash', 'sh', 'shell', 'zsh'])
const COMMENT = /(^\s*#)|(\s#(\s|$))/

function pages(dir = ROOT) {
  const out = []
  for (const name of readdirSync(dir)) {
    if (SKIP.has(name)) continue
    const p = join(dir, name)
    if (statSync(p).isDirectory()) out.push(...pages(p))
    else if (name.endsWith('.md') && !['README.md', 'CONTRIBUTING.md'].includes(name)) out.push(p)
  }
  return out.filter((p) => !/\/releases\//.test(p))
}

// Lines of a region in an example file, between "# region <name>" and "# endregion <name>"
function region(file, name) {
  const lines = readFileSync(join(ROOT, file), 'utf8').split('\n')
  const start = lines.findIndex((l) => l.trim() === `# region ${name}`)
  const end = lines.findIndex((l) => l.trim() === `# endregion ${name}`)
  return start >= 0 && end > start ? lines.slice(start + 1, end) : null
}

// A port-forward started in the background, then used before waiting for its port
function raceProblems(lines) {
  const out = []
  let pending = false
  for (const l of lines) {
    const t = l.trim()
    if (!t) continue
    if (/port-forward\b.*&\s*$/.test(t)) { pending = true; continue }
    // waiting: a line that retries until the port answers (curl ... && break, inside a loop)
    if (/curl\b.*&&\s*break/.test(t)) { pending = false; continue }
    if (/^(for |done\b|do\b)/.test(t)) continue // a loop of port-forwards, or the loop around a wait
    if (pending) { out.push(`\`${t.slice(0, 60)}\` runs right after a background port-forward: wait for its port first (\`for i in \$(seq 30); do curl -s -o /dev/null http://localhost:<port> && break; sleep 1; done\`)`); pending = false }
  }
  return out
}

const problems = []
for (const path of pages()) {
  const rel = relative(ROOT, path)
  const text = readFileSync(path, 'utf8')
  // Links into this repository must point at something that exists
  for (const m of text.matchAll(/\{\{repo-(url|tree|raw)\}\}\/([^\s)`'"]+)/g)) {
    const target = m[2].replace(/\$\w+$/, '').replace(/\/$/, '')
    if (target && !existsSync(join(ROOT, target))) problems.push(`${rel}: {{repo-${m[1]}}}/${m[2]} points to ${target}, which doesn't exist`)
  }
  // Images and videos must be in public/
  for (const m of text.matchAll(/\((\/(?:images|media)\/[^)\s]+)\)|src="(\/(?:images|media)\/[^"]+)"/g)) {
    const asset = m[1] ?? m[2]
    if (!existsSync(join(ROOT, 'public', asset))) problems.push(`${rel}: ${asset} isn't in public/`)
  }
  const lines = text.split('\n')
  let fence = null
  let block = []
  let blockStart = 0
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i]
    const open = line.match(/^\s*(`{3,})(\w*)/)
    if (open && fence === null) {
      if (/\[(cURL|HTTPie)\]/i.test(line)) problems.push(`${rel}:${i + 1}: a cURL or HTTPie tab: show one curl command, in a plain bash block`)
      fence = { marks: open[1], lang: open[2] }; block = []; blockStart = i + 1; continue
    }
    if (fence && line.trim().startsWith(fence.marks) && line.trim().replace(/`/g, '') === '') {
      if (SHELL.has(fence.lang)) {
        block.forEach((l, j) => { if (COMMENT.test(l)) problems.push(`${rel}:${blockStart + j + 1}: a comment in a shell block: ${l.trim().slice(0, 70)}`) })
        raceProblems(block).forEach((p) => problems.push(`${rel}:${blockStart}: ${p}`))
        block.forEach((l, j) => {
          for (const m of l.matchAll(/\{\{(\w+)\}\}/g)) {
            problems.push(`${rel}:${blockStart + j + 1}: a Postman-style \`{{${m[1]}}}\`: keep the value in a shell variable instead`)
          }
        })
      }
      fence = null
      continue
    }
    if (fence) {
      if (line.trim().startsWith(fence.marks) && /^`+\s*\S/.test(line.trim()) && !/^`+$/.test(line.trim()))
        problems.push(`${rel}:${i + 1}: text after a code block's closing fence: the block doesn't close, and what follows renders as code`)
      block.push(line)
      continue
    }
    // Snippet imports: <<< @/deploy/<file>#<region>{bash}
    const snip = line.match(/^<<<\s+@\/(\S+?)#([\w-]+)\{(\w+)\}/)
    if (snip) {
      const shown = existsSync(join(ROOT, snip[1])) ? region(snip[1], snip[2]) : null
      if (!shown) { problems.push(`${rel}:${i + 1}: region \`${snip[2]}\` not found in ${snip[1]}`); continue }
      if (!SHELL.has(snip[3])) continue
      shown.forEach((l) => { if (COMMENT.test(l)) problems.push(`${rel}:${i + 1}: ${snip[1]}#${snip[2]} shows a comment: ${l.trim().slice(0, 60)}`) })
      raceProblems(shown).forEach((p) => problems.push(`${rel}:${i + 1}: ${snip[1]}#${snip[2]}: ${p}`))
    }
  }
}

if (problems.length) {
  console.error(`Page check failed (${problems.length}):\n` + problems.map((p) => `  ${p}`).join('\n'))
  process.exit(1)
}
console.log('Page check passed: shell blocks paste cleanly, port-forwards are waited for, no Postman-style requests.')
