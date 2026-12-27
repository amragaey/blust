# Known limits

- **Handlers can't use host services:** no logging, clock, files, outbound network or database
  inside a handler. Do that work in your own layer around `app.respond`.
- No per-router middleware, templates, cookies, sessions, WebSockets or async handlers.
- `blust.files` serves what your state holds in memory, not a directory on disk.
- One core per process; use `listen_shared` to run several on Linux. A runtime trap in a handler
  is expected to stop that process.
- Body schemas in `/openapi.json` are the ones you write with `app.schema`. Nothing derives them
  from your types or validates requests against them.
- No TLS or HTTP/2 in Blust itself.
