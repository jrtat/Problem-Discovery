// bench-tool-bridge: register benchmark-owned tools in DSH under their ORIGINAL
// names, using their JSON Schema, and forward each call to the adapter's local
// HTTP bridge (bench_core.bridge.ToolBridge). No MCP namespacing, no tool code in
// the model sandbox: state stays inside the benchmark adapter process.
//
// Plugin config (from the per-task overlay row):
//   url        base URL of the bridge, e.g. http://127.0.0.1:51234
//   token      optional shared secret sent as X-Bridge-Token
//   timeoutMs  optional per-call fetch timeout (default 10 min)

import http from 'node:http'
import https from 'node:https'

// Node's global fetch (undici) enforces a 300 s headersTimeout independently
// of AbortSignal.timeout.  Bridge calls are synchronous on the Python side:
// the server sends no response headers until the benchmark tool returns, so
// a legitimate long decompile (>300 s) was reported as "fetch failed" even
// though the tool was still working.  Use the native HTTP client, which has
// no hidden headers deadline, and enforce only the configured overall budget.
export function requestJson(url, { method = 'GET', headers = {}, body = null, timeoutMs = 600000 } = {}) {
  return new Promise((resolve, reject) => {
    const target = new URL(url)
    const lib = target.protocol === 'https:' ? https : http
    const payload = body === null || typeof body === 'undefined' ? null : Buffer.from(String(body), 'utf8')
    const reqHeaders = { ...headers }
    if (payload !== null) reqHeaders['Content-Length'] = String(payload.length)
    let settled = false
    const finish = (fn, value) => {
      if (settled) return
      settled = true
      clearTimeout(timer)
      fn(value)
    }
    const req = lib.request(target, { method, headers: reqHeaders }, (res) => {
      const chunks = []
      res.on('data', (chunk) => chunks.push(chunk))
      res.on('end', () => finish(resolve, {
        status: res.statusCode || 0,
        text: Buffer.concat(chunks).toString('utf8'),
      }))
      res.on('error', (err) => finish(reject, err))
    })
    const timer = setTimeout(() => {
      const err = new Error(`bridge request timed out after ${timeoutMs}ms`)
      req.destroy(err)
      finish(reject, err)
    }, timeoutMs)
    req.on('error', (err) => finish(reject, err))
    if (payload !== null) req.write(payload)
    req.end()
  })
}

const TYPE_DEFAULTS = {
  object: {}, array: [], string: '', number: 0, integer: 0, boolean: false, null: null,
}

/** Reduce an OpenAI-style parameter schema to the enforced subset dsh-tools accepts.
 *  Anything unsupported (additional keywords, union types, tuple items, anyOf, ...)
 *  collapses to an unconstrained or coarser node; the bridge does exact validation. */
function toSupported(node, depth = 0) {
  if (!node || typeof node !== 'object' || Array.isArray(node) || depth > 32) return {}
  const out = {}
  const type = node.type
  if (typeof type === 'string' && ['object', 'array', 'string', 'number', 'integer', 'boolean', 'null'].includes(type)) {
    out.type = type
  } else if (typeof type === 'string' && type === 'any') {
    return {}
  }
  if (Array.isArray(node.oneOf) && node.oneOf.length >= 2) {
    const branches = node.oneOf.map(b => toSupported(b, depth + 1))
    if (branches.every(b => typeof b.type === 'string' && ['string', 'number', 'integer', 'boolean', 'null'].includes(b.type))) {
      const types = [...new Set(branches.map(b => b.type))]
      if (types.length === 1) { out.type = types[0] } else { delete out.type; out.oneOf = branches.map(b => ({ type: b.type })) }
      copyAnnotations(node, out)
      return out
    }
    return {}
  }
  if (out.type === 'object' || (out.type === undefined && node.properties && typeof node.properties === 'object')) {
    out.type = 'object'
    const props = {}
    for (const [k, v] of Object.entries(node.properties || {})) props[k] = toSupported(v, depth + 1)
    out.properties = props
    if (Array.isArray(node.required)) {
      const req = node.required.filter(k => typeof k === 'string' && Object.hasOwn(props, k))
      if (req.length > 0) out.required = req
    }
  } else if (out.type === 'array') {
    if (node.items && typeof node.items === 'object' && !Array.isArray(node.items)) out.items = toSupported(node.items, depth + 1)
  } else if (out.type !== undefined) {
    if (Array.isArray(node.enum) && node.enum.length > 0 && node.enum.every(v => v === null || typeof v !== 'object')) {
      if (out.type === 'integer' && node.enum.every(v => Number.isInteger(v))) out.enum = node.enum
      else if (out.type === 'number' && node.enum.every(v => typeof v === 'number')) out.enum = node.enum
      else if (out.type === 'string' && node.enum.every(v => typeof v === 'string')) out.enum = node.enum
      else if (out.type === 'boolean' && node.enum.every(v => typeof v === 'boolean')) out.enum = node.enum
    }
    if (Object.hasOwn(node, 'const') && (node.const === null || typeof node.const !== 'object')) {
      if (!out.enum) out.const = node.const
    }
  }
  copyAnnotations(node, out)
  return out
}

function copyAnnotations(src, dst) {
  for (const k of ['description', 'title']) {
    if (typeof src[k] === 'string') dst[k] = src[k]
  }
  return dst
}

/** Map an unconstrained value to a schema-derived default for optional missing params. */
function defaultsFor(schema, depth = 0) {
  if (!schema || typeof schema !== 'object') return {}
  if (schema.type === 'object' && schema.properties) {
    const out = {}
    for (const [k, v] of Object.entries(schema.properties)) {
      if (v && typeof v === 'object' && typeof v.default !== 'undefined') out[k] = v.default
      else if (v && v.type === 'object' && v.properties) {
        const nested = defaultsFor(v, depth + 1)
        if (Object.keys(nested).length > 0) out[k] = nested
      }
    }
    return out
  }
  return {}
}

function errText(err) {
  if (err && typeof err.message === 'string') return err.message
  try { return String(err) } catch { return 'unknown error' }
}

export const name = 'bench-tool-bridge'
// Cordis dependency declaration: the plugin cannot register tools without the
// tools registry, so it waits for that service before apply() runs.
export const inject = ['tools']

export async function apply(ctx, config) {
  const base = String(config?.url || '').replace(/\/+$/, '')
  if (!base) throw new Error('bench-tool-bridge: config.url is required')
  const token = typeof config?.token === 'string' ? config.token : ''
  const timeoutMs = Number(config?.timeoutMs) > 0 ? Number(config.timeoutMs) : 600000
  const headers = { 'Content-Type': 'application/json', ...(token ? { 'X-Bridge-Token': token } : {}) }

  // Fetch the manifest before registering anything: if the bridge is down the
  // plugin load fails loudly (the runner then reports a startup error).
  let manifest
  try {
    const res = await requestJson(`${base}/manifest`, { headers, timeoutMs: 30000 })
    if (res.status < 200 || res.status >= 300) throw new Error(`HTTP ${res.status}`)
    manifest = JSON.parse(res.text)
  } catch (err) {
    throw new Error(`bench-tool-bridge: cannot fetch manifest from ${base}: ${errText(err)}`)
  }
  ctx.effect(function* () {
    // restate for clarity: registration disposers are owned by this effect
    const tools = Array.isArray(manifest?.tools) ? manifest.tools : []
    for (const tool of tools) {
      const name = String(tool.name || '')
      if (!name) throw new Error('bench-tool-bridge: manifest tool without a name')
      const description = String(tool.description || name)
      // Keep the original schema as the model-facing parameter declaration. If it
      // falls outside the enforced subset (e.g. default/x-... keywords, nullable
      // unions), degrade the declaration only; the adapter validates exact args.
      let parameters
      try {
        parameters = toSupported(tool.inputSchema)
        if (!parameters.type) parameters.type = 'object'
        if (parameters.type !== 'object') parameters = { type: 'object' }
      } catch {
        parameters = { type: 'object' }
      }
      yield ctx.tools.register({
        name,
        description,
        parameters,
        output: {
          // Multimodal-aware output (OSINT tools: browser screenshots, frame grabs).
          // `images` is optional; existing text-only tools still return {text}.
          schema: {
            type: 'object',
            properties: {
              text: { type: 'string' },
              images: {
                type: 'array',
                items: {
                  type: 'object',
                  properties: {
                    attachmentId: { type: 'string' },
                    mediaType: { type: 'string' },
                    bytes: { type: 'integer' },
                    width: { type: 'integer' },
                    height: { type: 'integer' },
                    name: { type: 'string' },
                  },
                },
              },
            },
            required: ['text'],
          },
          render(_args, value) {
            const blocks = [{ type: 'text', text: String(value?.text ?? '') }]
            for (const img of Array.isArray(value?.images) ? value.images : []) {
              blocks.push({ type: 'image', attachment: img })
            }
            return blocks
          },
        },
        async execute(args, exec) {
          const callId = String(exec?.callId || exec?.rootCallId || '')
          const payload = { name, arguments: args && typeof args === 'object' ? args : {}, callId }
          let raw
          try {
            raw = await requestJson(`${base}/call`, {
              method: 'POST', headers, body: JSON.stringify(payload), timeoutMs,
            })
          } catch (err) {
            throw new Error(`bench-tool-bridge: call to "${name}" failed: ${errText(err)}`)
          }
          let out
          try { out = JSON.parse(raw.text) } catch (err) { throw new Error(`bench-tool-bridge: "${name}" returned non-JSON (HTTP ${raw.status})`) }
          if (raw.status < 200 || raw.status >= 300 || out?.ok === false) throw new Error(String(out?.content ?? `tool "${name}" failed (HTTP ${raw.status})`))
          if (out?.conclude_turn === true && typeof exec?.concludeTurn === 'function') exec.concludeTurn()
          const text = typeof out?.content === 'string' ? out.content : JSON.stringify(out?.content ?? '')
          const images = []
          if (Array.isArray(out?.images) && out.images.length > 0) {
            const attachments = ctx.get('attachments')
            if (!attachments) throw new Error(`bench-tool-bridge: "${name}" returned images but this DSH profile has no attachment store`)
            for (const raw of out.images.slice(0, 8)) {
              try {
                const mediaType = String(raw?.mimeType || raw?.mediaType || 'image/png')
                const data = new Uint8Array(Buffer.from(String(raw?.data || ''), 'base64'))
                const ref = await attachments.saveImage({ data, mediaType, name: raw?.name ? String(raw.name).slice(0, 120) : undefined })
                images.push(ref)
              } catch (err) {
                images.push(null)
                // keep a textual note in the model-facing text instead of failing the call
                out.content = `${text}\n[bench-tool-bridge: one image could not be attached: ${errText(err)}]`
              }
            }
          }
          return { text: typeof out?.content === 'string' ? out.content : text, images: images.filter(Boolean) }
        },
      })
    }
  })
}
