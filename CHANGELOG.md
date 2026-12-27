# Changelog

## 0.3.0 (2026-12-27)

- `app.schema`: request and response schemas in `/openapi.json`.
- `app.listen_shared`: one process per core on the same port (Linux).

## 0.2.0 (2026-12-27)

- Cells: `blust.cors`, `blust.helmet`, `blust.auth`, `blust.jwt`, `blust.files`, `blust.form`,
  `blust.compress`, `blust.ratelimit`.
- `app.mount` and `blust.Router`, `app.not_found`, `app.head`, `app.options`, `app.after`.
- Middleware now runs on every request, including 404 and 405.
- Request values with `res.put` and `res.local`, the request time with `res.now`.
- Serve from your own layer with `app.build` and `app.respond`; `app.listen_all` for containers.
- Production guide, server example and Dockerfile. Linux x86-64 in CI.

## 0.1.0

- First release: routing, middleware, JSON, OpenAPI docs.
