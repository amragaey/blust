# Known limits

- **Handlers can't use host services:** no logging, clock, files, outbound network or database
  inside a handler. Do that work in your own layer around `app.respond`.
- No per-router middleware, templates, cookies, sessions, WebSockets or async handlers.
- `blust.files` serves what your state holds in memory, not a directory on disk.
- One core per process; use `listen_shared` to run several on Linux. A runtime trap in a handler
  is expected to stop that process.
- `/openapi.json` has paths, methods and path parameters, but no body schemas.
- No TLS or HTTP/2 in Blust itself.
