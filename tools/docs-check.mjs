// Checks what the VitePress build cannot: EN/RU parity and project data.
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { dirname, join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const docs = join(dirname(fileURLToPath(import.meta.url)), '..', 'docs')
const STATUSES = ['TODO', 'IN_PROGRESS', 'BLOCKED', 'DONE', 'NOT_RUN']
const errors = []
const fail = (m) => errors.push(m)
const load = (n) => JSON.parse(readFileSync(join(docs, 'data', `${n}.json`), 'utf8'))

const SKIP = new Set(['node_modules', '.vitepress', 'data', 'public', 'README.md'])
const pages = (dir, root = dir) => readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
  if (SKIP.has(e.name)) return []
  const p = join(dir, e.name)
  return e.isDirectory() ? pages(p, root) : e.name.endsWith('.md') ? [relative(root, p)] : []
})
const en = new Set(pages(docs).filter((p) => !p.startsWith('ru/')))
const ru = new Set(pages(join(docs, 'ru')))
for (const p of [...en, ...[...ru].map((p) => join('ru', p))])
  if (!/^# \S|^layout: home/m.test(readFileSync(join(docs, p), 'utf8'))) fail(`empty page or no title: ${p}`)
for (const p of en) if (!ru.has(p)) fail(`missing Russian page: ru/${p}`)
for (const p of ru) if (!en.has(p)) fail(`missing English page: ${p}`)

const [sprints, tasks, requirements, metrics, decisions, questions, risks] =
  ['sprints', 'tasks', 'requirements', 'metrics', 'decisions', 'questions', 'risks'].map(load)
const index = (rows, name) => {
  const ids = new Set()
  for (const r of rows) { if (ids.has(r.id)) fail(`${name}: duplicate id ${r.id}`); ids.add(r.id) }
  return ids
}
const sprintIds = index(sprints, 'sprints')
const taskIds = index(tasks, 'tasks')
const reqIds = index(requirements, 'requirements')
index(metrics, 'metrics'); index(decisions, 'decisions'); index(questions, 'questions'); index(risks, 'risks')

const translated = (o, where) => {
  if (!o || typeof o !== 'object') return
  if ('en' in o || 'ru' in o) { if (!o.en || !o.ru) fail(`${where}: needs both en and ru`) }
  else for (const [k, v] of Object.entries(o)) translated(v, `${where}.${k}`)
}
for (const [name, rows] of Object.entries({ sprints, tasks, requirements, metrics, decisions, questions, risks }))
  for (const r of rows) translated(r, `${name}/${r.id}`)

const byId = new Map(tasks.map((t) => [t.id, t]))
for (const t of tasks) {
  if (!sprintIds.has(t.sprint)) fail(`${t.id}: unknown sprint ${t.sprint}`)
  if (!STATUSES.includes(t.status)) fail(`${t.id}: unknown status ${t.status}`)
  for (const r of t.requirements) if (!reqIds.has(r)) fail(`${t.id}: unknown requirement ${r}`)
  for (const d of t.dependsOn) {
    if (!taskIds.has(d)) fail(`${t.id}: unknown dependency ${d}`)
    else if (t.status === 'DONE' && byId.get(d).status !== 'DONE') fail(`${t.id}: done before its dependency ${d}`)
  }
  if (!['P0', 'P1', 'P2'].includes(t.priority)) fail(`${t.id}: unknown priority ${t.priority}`)
  if (t.status === 'BLOCKED' && !t.blocker) fail(`${t.id}: BLOCKED needs a blocker`)
  if (t.status === 'DONE' && !t.evidence.length) fail(`${t.id}: DONE needs evidence`)
}
const seen = new Map()
const visit = (id) => {
  if (seen.get(id) === 'done' || !byId.has(id)) return
  if (seen.get(id) === 'open') return fail(`dependency cycle at ${id}`)
  seen.set(id, 'open'); byId.get(id).dependsOn.forEach(visit); seen.set(id, 'done')
}
taskIds.forEach(visit)
const release = new Set()
const collect = (id) => { if (!release.has(id) && byId.has(id)) { release.add(id); byId.get(id).dependsOn.forEach(collect) } }
collect(tasks.filter((t) => !t.afterRelease).at(-1).id)
for (const t of tasks) if (!release.has(t.id) && !t.afterRelease) fail(`${t.id}: the release can be reached without this task`)
for (const r of requirements) if (!tasks.some((t) => t.requirements.includes(r.id))) fail(`${r.id}: no task covers it`)
for (const m of metrics) if (m.measured !== null && !(m.device && m.evidence)) fail(`metric ${m.id}: a measurement needs device and evidence`)
for (const d of decisions) if (d.adr && !readdirSync(join(docs, 'dev/adr')).some((f) => f.startsWith(d.adr))) fail(`${d.id}: ADR ${d.adr} not found`)

for (const r of [...requirements, ...metrics]) {
  const url = r.page.split('#')[0]
  const p = url.slice(1) + (url.endsWith('/') ? 'index.md' : '.md')
  if (!en.has(p)) fail(`${r.id}: page ${r.page} not found`)
}

const voices = load('voices')
for (const v of voices.voices) {
  translated(v, `voices/${v.lang}/${v.id}`)
  if (!v.credit || !v.license) fail(`voices/${v.lang}/${v.id}: needs a credit and a license`)
  for (const p of voices.phrases)
    if (!existsSync(join(docs, 'public/voices', v.lang, `${v.id}-${p.id}.mp3`))) fail(`voices/${v.lang}/${v.id}: no sample ${p.id}`)
}

if (errors.length) { console.error(errors.map((e) => `✗ ${e}`).join('\n')); process.exit(1) }
console.log(`✓ docs check: ${en.size} pages in each language, ${tasks.length} tasks, ${requirements.length} requirements`)
