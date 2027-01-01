# Changelog

## 0.7.0 (2027-01-01)

- Built and tested on Blood 0.0.30. No changes to Blust's API. On ARM (including Apple silicon),
  Blood now needs Clang 18 or Apple Clang 17, or newer.
- Requests sent one at a time are about 8% slower than on Blood 0.0.27, measured on an Apple M4 Max.
  Blood's own `pkg/http` server slowed by about 5% in the same test. Pipelined speed is unchanged.
- `param` no longer stops the program when a route's parameter name has non-English letters.

## 0.6.0 (2026-12-30)

- Built and tested on Blood 0.0.27. Root `Grant` entries now carry `source: .Blood`. `blust.tls`
  takes `tls.Server` and needs a `tls.Tls` layer at `main`. `blust.jwt` still runs as middleware:
  it checks HS256 with `std.crypto` because handlers cannot declare `needs { crypto.Crypto }`.
- Call `blust.tls.close(server)` where you called `server.close()`.

## 0.5.1 (2026-12-30)

- **Security fix:** under `app.listen`, `res.now()` was always 0 (0.2.0 to 0.5.0). Signed-cookie
  sessions never expired on the server, and `blust.jwt` rejected every token. Apps served through their
  own layer were not affected. Sessions issued by the old code are now treated as expired.
- Faster `app.listen` with pipelined requests (about 3-4%): only the current request is copied, and the
  date is parsed once a second. `req.rx` no longer holds the requests that follow.
- Faster response headers: `res.set` and `res.header` compare names without allocating.

## 0.5.0 (2026-12-29)

- `blust.sse`: server-sent events. Handlers subscribe and publish.

## 0.4.0 (2026-12-29)

- `blust.tls`: HTTPS (TLS 1.3, HTTP/1.1) around any `http.App` layer.
- `blust.session`: sessions in a signed cookie, with expiry.

## 0.3.2 (2026-12-29)

- Built and tested on Blood 0.0.26. No changes to the library code.
- Blood 0.0.26 rejects undeclared packages: add `Dep { name: "html", source: .Blood }` if you call `html.escape_text`.
- Upgrading: run `blood pkg update` to refresh your `package.lock`.
- Benchmarks were not rerun; the published numbers are from Blood 0.0.25.
- Fixed: the starter template's Docker image now listens on 8080, the port its instructions publish.
- A guide to writing cells, API doc comments and the website at blust.dev.

## 0.3.1 (2026-12-27)

- Built and tested on Blood 0.0.25. No code changes.
- Starter template, agent guide (`template/AGENTS.md`) and an installable skill.
- `SECURITY.md`, a pinned CI action and `.blood/` in `.gitignore`.
- Benchmarks rerun on 0.0.25. New wordmark.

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
