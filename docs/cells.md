# Cells

The core stays small. Everything else is a **cell**: a package you plug in only if you want it.

| Kind | Purpose | Plugs into | Cells |
|---|---|---|---|
| Middleware | Request and response processing | `app.use`, `app.after` | [cors](../cells/cors), [helmet](../cells/helmet), [auth](../cells/auth), [jwt](../cells/jwt), [compress](../cells/compress), [ratelimit](../cells/ratelimit) |
| Codecs | Serialization and parsing | functions you call in a handler | [form](../cells/form) |
| Plugins | Extra capabilities | routes or middleware | [files](../cells/files) |
| Connectors | External services and databases | your own layer around `app.respond` | [example](../examples/shell) |

## Add one

Add a line per cell to the `deps` in your `package.blood`, then `blood pkg lock`:

```blood
Dep { name: "blust.cors", source: .Git { url: "https://github.com/amragaey/blust.git", tag: "v0.3.1", path: "cells/cors" }, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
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

## Write one

1. A folder in `cells/<name>` with a `package.blood` that depends on `blust`. Name the package
   `blust.<name>` and use the same namespace: Blood requires the two to match.
2. Middleware is `pub fn name<S: ?Discard>(req: http.Request, mut res: blust.Res, state: S)`.
3. Take configuration through a trait on the state. Stored functions cannot capture values.
4. No host services inside a cell's handler. Cells that need I/O are connectors, and are called
   from the user's layer.
5. A test for what it allows, and one for what it refuses.
