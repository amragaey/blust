import express from 'express'
const app = express()
app.disable('x-powered-by'); app.disable('etag')
app.get('/', (req, res) => res.type('text/plain').send('Hello, World!'))
app.get('/users/:id', (req, res) => Number(req.params.id) === 42 ? res.json({ id: 42, name: 'Ada' }) : res.sendStatus(404))
app.listen(18090, '127.0.0.1')
