import Fastify from 'fastify'
const app = Fastify({ logger: false })
app.get('/', (req, reply) => { reply.type('text/plain').send('Hello, World!') })
app.get('/users/:id', (req, reply) => { Number(req.params.id) === 42 ? reply.send({ id: 42, name: 'Ada' }) : reply.code(404).send() })
await app.listen({ port: 18090, host: '127.0.0.1' })
