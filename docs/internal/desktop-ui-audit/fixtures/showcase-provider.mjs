// Synthetic test endpoint for the Desktop audit. Loopback only, with fixed text
// replies and no tool calls, persistence or outbound requests.
import { createServer } from 'node:http'
import { setTimeout as delay } from 'node:timers/promises'

const models = ['mock-model', 'mock-alternate']
const reply = [
  '### Synthetic Desktop showcase',
  '',
  'This reply is scripted for the visual audit.',
  '',
  '| Surface | Sample |',
  '| --- | --- |',
  '| Chat | Table and Markdown |',
  '| Code | A static code fence |',
  '',
  '```js',
  'const sample = "Visual fixture only"',
  '```',
  '',
  '```mermaid',
  'graph TD',
  '  Draft --> Review',
  '  Review --> Complete',
  '```',
  '',
].join('\n')

function json(res, status, body) {
  res.writeHead(status, { 'Content-Type': 'application/json' })
  res.end(JSON.stringify(body))
}

async function readBody(req) {
  const chunks = []
  let bytes = 0

  for await (const chunk of req) {
    bytes += chunk.length
    if (bytes > 1024 * 1024) {
      throw new Error('Request exceeds fixture limit')
    }
    chunks.push(chunk)
  }

  return JSON.parse(Buffer.concat(chunks).toString('utf8'))
}

const server = createServer(async (req, res) => {
  if (req.method === 'GET' && req.url === '/v1/models') {
    json(res, 200, { object: 'list', data: models.map(id => ({ id, object: 'model', owned_by: 'showcase' })) })
    return
  }

  if (req.method !== 'POST' || req.url !== '/v1/chat/completions') {
    json(res, 404, { error: 'Unknown showcase route' })
    return
  }

  let request
  try {
    request = await readBody(req)
  } catch {
    if (!res.destroyed) json(res, 400, { error: 'Invalid showcase request' })
    return
  }

  const model = request?.model
  if (!models.includes(model) || !Array.isArray(request.messages)) {
    json(res, 400, { error: 'Expected a showcase model and messages' })
    return
  }

  const turn = { id: 'chatcmpl-showcase', model, created: 0 }
  if (!request.stream) {
    json(res, 200, {
      ...turn, object: 'chat.completion',
      choices: [{ index: 0, finish_reason: 'stop', message: { role: 'assistant', content: reply } }]
    })
    return
  }

  res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store' })
  const chunk = (delta, finish_reason = null) => {
    res.write(`data: ${JSON.stringify({
      ...turn, object: 'chat.completion.chunk', choices: [{ index: 0, delta, finish_reason }]
    })}\n\n`)
  }

  chunk({ role: 'assistant', content: '' })
  const latest = request.messages.findLast(message => message?.role === 'user')?.content
  const interval = typeof latest === 'string' && latest.includes('Showcase slow') ? 750 : 25
  for (const part of reply.match(/[^\n]*\n|[^\n]+$/g) ?? []) {
    await delay(interval)
    if (res.destroyed) return
    chunk({ content: part })
  }
  chunk({}, 'stop')
  res.end('data: [DONE]\n\n')
})

server.listen(0, '127.0.0.1', () => {
  console.log(`Synthetic provider listening at http://127.0.0.1:${server.address().port}/v1`)
})
