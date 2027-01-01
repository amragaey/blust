# Cells

The core stays small. Everything else is a **cell**: a package you plug in only if you want it.

| Kind | Purpose | Plugs into | Cells |
|---|---|---|---|
| Middleware | Request and response processing | `app.use`, `app.after` | [cors](../cells/cors), [helmet](../cells/helmet), [auth](../cells/auth), [jwt](../cells/jwt), [compress](../cells/compress), [ratelimit](../cells/ratelimit) |
| Codecs | Serialization and parsing | functions you call in a handler | [form](../cells/form) |
| Plugins | Extra capabilities | routes or middleware | [files](../cells/files), [session](../cells/session) |
| Transport | How requests arrive | `main`, around your layer | [tls](../cells/tls), [sse](../cells/sse) |
| Connectors | External services and databases | your own layer around `app.respond` | [example](../examples/shell) |

## Add one

Add a line per cell to the `deps` in your `package.blood`, then `blood pkg lock`:

```blood
Dep { name: "blust.cors", source: .Git { url: "https://github.com/amragaey/blust.git", tag: "v0.7.0", path: "cells/cors" }, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
```

```blood
app.use(blust.helmet.secure)
app.use(blust.cors.open) // any origin, no credentials
```

To allow only your own origins, say so on your state:

```blood
impl blust.cors.Config for Site {
    fn cors(state: Self) -> blust.cors.Options {
        blust.cors.Options { origins: ["https://app.example"], credentials: true }
    }
}

app.use(blust.cors.guard)
```

`blust.auth.bearer`, `blust.auth.api_key` and `blust.auth.basic` each read a secret through a trait on your state
(`blust.auth.Bearer`, `blust.auth.ApiKey`, `blust.auth.Basic`), then `app.use` them. `blust.jwt.verify` checks HS256 tokens,
requires `exp` and `sub`, and hands the subject to your handler as `res.local("sub")`. The package is
`blust.jwt`, and it needs the first-party `jwt` package.

| Cell | Use | Note |
|---|---|---|
| `blust.files` | `app.use(blust.files.serve)` | Implement `blust.files.Source` on your state; ETag and 304 included |
| `blust.form` | `blust.form.field(req, "name")` | URL-encoded form fields |
| `blust.compress` | `app.after(blust.compress.gzip)` | Text bodies of 1 KiB or more |
| `blust.ratelimit` | `app.use(blust.ratelimit.throttle)` | One token bucket for the whole server; implement `blust.ratelimit.Limited` |
| `blust.session` | `blust.session.start`, `read`, `end` | Signed cookie; implement `blust.session.Keys` |
| `blust.tls` | `blust.tls.listen(8443u16, server)?` | HTTPS without a proxy; [example](../examples/https). Provide `tls.Unaudited` at `main`. Blood's TLS is unaudited |
| `blust.sse` | `blust.sse.subscribe`, `publish`, then `blust.sse.listen` | Server-sent events; [guide](events.md). One process only |

## Write one

Anyone can add a cell. Follow [Write a cell](writing-cells.md): three files, a test and a pull request.

## Community cells

Cells maintained outside this repository. None yet.
