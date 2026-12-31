// Dump DSH session stores into plain JSONL, one file per session id.
//
//   node dump_sessions.mjs <sessions-root> <out-dir> [nameFilter]
//
// Session stores live at <root>/<cwd-slug>/<session-…>/session.v4.jsonl.zstd.
// Each line is one event; the store keeps full, untruncated tool output (unlike the
// runner's --json stream, which caps every string at 8 KiB).
import { readFileSync, readdirSync, statSync, writeFileSync, mkdirSync } from 'node:fs'
import { join, basename } from 'node:path'
import zlib from 'node:zlib'

const [root, outDir, filter] = process.argv.slice(2)
if (!root || !outDir) {
  console.error('usage: node dump_sessions.mjs <sessions-root> <out-dir> [nameFilter]')
  process.exit(2)
}
mkdirSync(outDir, { recursive: true })

const dirs = []
for (const entry of readdirSync(root)) {
  if (filter && !entry.includes(filter)) continue
  const dir = join(root, entry)
  if (statSync(dir).isDirectory()) dirs.push(dir)
}

let written = 0
let bytes = 0
for (const dir of dirs) {
  for (const entry of readdirSync(dir)) {
    const store = join(dir, entry, 'session.v4.jsonl.zstd')
    let text
    try {
      text = zlib.zstdDecompressSync(readFileSync(store)).toString('utf8')
    } catch {
      continue
    }
    const lines = text.split('\n').filter((l) => l.trim())
    if (!lines.length) continue
    let id = null
    try {
      id = JSON.parse(lines[0]).id ?? null
    } catch { /* keep the directory name as the identity */ }
    const name = (id || entry).replace(/[^\w.-]/g, '_')
    writeFileSync(join(outDir, `${name}.jsonl`), text)
    written += 1
    bytes += Buffer.byteLength(text)
  }
}
console.log(JSON.stringify({ sessions: written, megabytes: +(bytes / 1e6).toFixed(1), out: outDir }))
