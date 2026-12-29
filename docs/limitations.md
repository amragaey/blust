# Known limits

- **Handlers can't use host services:** no logging, clock, files, outbound network or database
  inside a handler. Do that work in your own layer around `app.respond`.
- No per-router middleware, templates, server-side sessions, WebSockets or async handlers.
  `blust.session` keeps a session in a signed cookie.
- Server-sent events (`blust.sse`) reach the clients of one process only, and Ctrl-C cuts open
  streams. [Details](events.md).
- `blust.files` serves what your state holds in memory, not a directory on disk.
- One core per process; use `listen_shared` to run several on Linux. A runtime trap in a handler
  is expected to stop that process.
- Body schemas in `/openapi.json` are the ones you write with `app.schema`. Nothing derives them
  from your types or validates requests against them.
- No HTTP/2. HTTPS is the `blust.tls` cell (TLS 1.3, HTTP/1.1), on Blood's unaudited TLS.
