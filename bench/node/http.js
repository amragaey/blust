import { createServer } from 'node:http'
createServer((req, res) => {
  const user = req.url.startsWith('/users/') ? Number(req.url.slice(7)) : null
  if (req.url === '/') { res.setHeader('content-type', 'text/plain'); return res.end('Hello, World!') }
  if (user === 42) { res.setHeader('content-type', 'application/json'); return res.end(JSON.stringify({ id: user, name: 'Ada' })) }
  res.statusCode = 404; res.end()
}).listen(18090, '127.0.0.1')
