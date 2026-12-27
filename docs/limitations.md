# Known limits

- **Handlers can't use host services:** no logging, clock, files, outbound network or database
  inside a handler. Passed-in state, such as a map behind a mutex, works. This is the biggest gap.
- Middleware runs only for requests that match a route, not on 404 or 405.
- No sub-routers, static files, templates, cookies, sessions or async handlers.
- One core. A runtime trap in a handler is expected to stop the server.
- `/openapi.json` has paths, methods and path parameters, but no body schemas.
- `listen` binds to loopback only.
