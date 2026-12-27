import { Hono } from 'hono'
import { serve } from '@hono/node-server'
const app = new Hono()
app.get('/', (c) => c.text('Hello, World!'))
app.get('/users/:id', (c) => Number(c.req.param('id')) === 42 ? c.json({ id: 42, name: 'Ada' }) : c.body(null, 404))
serve({ fetch: app.fetch, port: 18090, hostname: '127.0.0.1' })
