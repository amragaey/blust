---
name: blust
description: Build web apps and APIs with Blust, the tiny, fast web framework for the Blood language. Use when writing or changing code that imports blust.
---
# Building with Blust (read this before writing code)

Blust is a tiny, fast web framework for **Blood**, a new language. Blood looks like Rust but
is not Rust, and Blust may look like frameworks you know but has its own API. Do not guess: copy the patterns
here and in `main.blood`, run the compiler, and fix what it says.

## Work loop

```sh
blood pkg lock   # FIRST in a fresh copy (even though package.lock exists), and after changing package.blood
blood check      # types; add --format=json for machine-readable errors
blood test
blood lint
blood run        # serves on PORT, default 3000
```

Done means all of `check`, `test` and `lint` pass and the new behaviour has a test.
For the language itself, run `blood guide`. For the signature of anything, `blood show <name>`,
for example `blood show blust.cors.Options`.

## The shape of an app

```blood
fn hello(req: http.Request, mut res: blust.Res, state: State) {   // always all three
    res.send("hi ${blust.param(req, "name")}")
}

let app = blust.App.new(State {})          // `()` if you have no state
app.use(guard)                             // runs before every request
app.get("/hello/:name", hello)             // also post, put, patch, delete
```

| Read | Write |
|---|---|
| `blust.param(req, "id")` returns `str`, "" if absent | `res.send(text)`, `res.html(markup)` |
| `blust.query(req, "q")` | `res.json(value)`, the type has `@derive(std.Json)` |
| `blust.body<T>(req)` returns `Option<T>` | `res.status(201u16)` |
| `req.header("name") ?? ""` | `res.set(name, value)`, `res.redirect(url)` |

Middleware has the same signature as a handler and **must call `res.next()`** to continue.
`app.after(f)` runs after the response. `res.put(k, v)` and `res.local(k)` pass values along.

## `res.html` does not escape

Never put user input into HTML as it is. Add `Dep { name: "html", source: .Blood }` and write
`html.escape_text(name)` for text, `html.escape_attr(value)` inside attributes:

```blood
res.html("<h1>Thank you, ${html.escape_text(name)}</h1>")
```

## Small things you will need

| Need | Code |
|---|---|
| Environment variable (in `main` only) | `std.sys.Env.var_non_empty("NAME") ?? ""` |
| Empty 204 response | `res.status(204u16)` then `res.send("")` |
| Delete from a `Vec` | build a new one without the item, assign it: `all = kept` |
| Method as text | `http.method_name(req.head.method)` gives `GET`; `${req.head.method}` gives `Method.Get` |
| Form field | `blust.form.field(req, "name")`, "" unless the content type is URL-encoded |

## Rules that are easy to break

1. **Handlers cannot do I/O.** No printing, files, clock, environment, database or outbound
   requests inside a handler or middleware. Put the data in the state, or do the I/O in a layer
   (below). Read the environment in `main` and keep the values in the state.
2. **Parameters are borrowed.** To store one, write `fn site(move token: str)` and call
   `site(move token)`, or `.clone()` it.
3. **No closures as handlers.** Use a named `fn`. Configuration goes in the state.
4. **Changing shared data** needs `std.sync.Mutex`: `state.items.with { mut all => all.push(x) }`.
5. **Strings are owned.** To keep or return one you only borrowed, add `.clone()`.
6. **Name the type when the compiler cannot infer it:** `let x: Option<str> = .None`.
7. **A call that can fail** is `f()?` inside a function marked `fails`, or
   `let x: Option<T> = try f()` to turn the failure into `.None`.
8. **In tests, close the app** as the last line: `app.close()`, or what `main_tests.blood` does
   when the state owns a mutex.
9. **`caps` in `package.blood`:** `http`, `blust` and every `blust.*` cell need the full list, as in
   this template, and `http` needs the `grants` block. `html`, `jwt` and `ratelimit` take **no**
   `caps`. `bsqlite` takes `[.Clock, .Fs, .Random, .Stdio]`.

## Test without a server

```blood
let res = app.inject(http.TestReq.post("/notes").body_json(r#"{"text":"hi"}"#))
assert res.status == 201
assert blust.text(app.inject(http.TestReq.get("/notes/1"))) == r#"{"id":1,"text":"hi"}"#
```

`http.TestReq` also has `.get/.put/.patch/.delete(path)`, `.header(name, value)`,
`.bearer(token)` and `.body_text(text)`. A form test needs the header:
`.header("content-type", "application/x-www-form-urlencoded").body_text("name=Ada+L")`.
A request that cannot be sent, such as `.bearer("")`, gives 500, so assert exact statuses.

## Cells (add only what you use)

Add a `Dep` like the ones in `package.blood`, with `path: "cells/<name>"`, then `blood pkg lock`.

| Package | Use |
|---|---|
| `blust.helmet` | `app.use(blust.helmet.secure)` |
| `blust.cors` | `app.use(blust.cors.open)`, or implement `blust.cors.Config` on the state and use `.guard` |
| `blust.auth` | implement `blust.auth.Bearer` (`fn token(state: Self) -> str`), `app.use(blust.auth.bearer)`. An empty token refuses everyone |
| `blust.jwt` | implement `blust.jwt.Keys` (`fn secret`), `app.use(blust.jwt.verify)`, read `res.local("sub")` |
| `blust.form` | `blust.form.field(req, "name")` |
| `blust.compress` | `app.after(blust.compress.gzip)` |
| `blust.sse` | server-sent events: `blust.sse.subscribe(mut res, topic)`, `publish(mut res, topic, data)`, served by `blust.sse.listen` around your layer; see below |
| `blust.session` | implement `blust.session.Keys` (`fn session_secret`, 32+ bytes), then `blust.session.start`, `read`, `end` |
| `blust.tls` | HTTPS: `blust.tls.listen` around your layer; see `examples/https`. Also needs the `tls` dep, without the `http`, `tls` grant, and `provide { tls.Unaudited }` at `main` |
| `blust.files` | implement `blust.files.Source` (`fn file(state: Self, path: str) -> Option<str>`) |
| `blust.ratelimit` | implement `blust.ratelimit.Limited` (below), `app.use(blust.ratelimit.throttle)`. One bucket for all clients. Also add `Dep { name: "ratelimit", source: .Blood }` |

CORS only tells browsers who may read a response; the request still runs. Use `blust.auth` to
refuse callers.

A trait is implemented like this:

```blood
impl blust.auth.Bearer for State {
    fn token(state: Self) -> str { state.token.clone() }
}
```

The two with a less obvious shape:

```blood
impl blust.cors.Config for State {
    fn cors(state: Self) -> blust.cors.Options {
        blust.cors.Options { origins: ["https://example.com"] }
    }
}

// State has `bucket: ratelimit.AtomicLimiter`, built once with
// ratelimit.AtomicLimiter.new(ratelimit.Config.per_second(10u64, 20u64))
impl blust.ratelimit.Limited for State {
    fn limiter(state: Self) -> view ratelimit.AtomicLimiter { state.bucket }
}
```

`app.use` guards every route. To guard only some paths, wrap the check:

```blood
fn admin_only(req: http.Request, mut res: blust.Res, state: State) {
    let path = blust.path(req)
    if path == "/admin" || path.starts_with("/admin/") {
        blust.auth.bearer(req, mut res, state)
    } else {
        res.next()
    }
}
```

## Server-sent events

Add `Dep { name: "blust.sse", source: .Git { url: "https://github.com/amragaey/blust.git", tag: "v0.5.0", path: "cells/sse" }, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }` to `deps`. Handlers call `subscribe` and `publish`; `main` serves a layer with
`blust.sse.listen` instead of `app.listen`:

```blood
fn follow(req: http.Request, mut res: blust.Res, state: ()) {
    blust.sse.subscribe(mut res, "messages")
}

fn post(req: http.Request, mut res: blust.Res, state: ()) {
    let text: str = match try std.text.from_utf8(req.body_bytes().to_vec()) {
        .Ok(t) => t,
        .Err(_) => "",
    }
    blust.sse.publish(mut res, "messages", text)
    res.status(202u16)
}

fn site() -> blust.App<()> {
    let app = blust.App.new(())
    app.get("/events", follow)
    app.post("/messages", post)
    app
}

fn shut_down(move app: blust.App<()>) {
    app.close()
}

/// The layer owns the app. `blust.sse.listen` serves it.
layer Web(move app: blust.App<()>): http.App needs { std.sys.Clock } {
    defer shut_down(move app)

    fn routes(mut b: http.RouterBuilder) fails { http.RouteConflict } {
        blust.catch_all(mut b)?
    }

    fn handle(mut req: http.Request) -> http.Response {
        app.respond(mut req)
    }
}

pub fn main() fails { std.sys.IoError, http.RouteConflict } {
    provide { std.sys.Host } {
        let app = site()
        app.build()?
        provide { Web(move app) } { blust.sse.listen(3000u16)? }
    }
}
```

One process only, and Ctrl-C cuts open streams. There are no event names or replay.

## Databases, files, logging: a layer

Handlers cannot do I/O, so a layer around the app does it. The app still routes and guards the
request; the layer fills in the body afterwards. Add to `package.blood`:
`Dep { name: "bsqlite", source: .Blood, caps: [.Clock, .Fs, .Random, .Stdio] }`. In `site()` add
`app.get("/messages", messages)` and `app.post("/messages", messages)`, then replace `main`:

```blood
/// Only guards the route. The layer fills in the body after every middleware has passed.
fn messages(req: http.Request, mut res: blust.Res, state: State) {
    res.send("")
}

/// Database work. POST saves the request body; both methods return how many are stored.
fn count_messages(file: str, req: http.Request) -> str needs { std.sys.Fs } fails { bsqlite.Error } {
    let db = bsqlite.Database.open_rw(file)?
    defer bsqlite.Database.close(move db)
    let _ = db.exec("create table if not exists messages (body text not null)")?
    if req.head.method == .Post {
        let text: str = match try std.text.from_utf8(req.body_bytes().to_vec()) {
            .Ok(t) => t,
            .Err(_) => "",
        }
        let params: Vec<bsqlite.OwnedVal> = [bsqlite.OwnedVal.text(text)]
        let _ = db.exec_params("insert into messages values (?)", params.view_of())?
    }
    let rows = db.query("select count(*) from messages")?
    let n = if rows.cell(0u64, 0u64) is .Some(cell) { cell.as_i64() ?? 0 } else { 0 }
    "${n}\n"
}

fn shut_down(move app: blust.App<State>) {
    app.close().close()
}

layer Db(move app: blust.App<State>, move file: str): http.App needs { std.sys.Clock, std.sys.Fs, std.sys.Stdio } {
    defer shut_down(move app)   // required: the layer owns the app

    fn routes(mut b: http.RouterBuilder) fails { http.RouteConflict } {
        blust.catch_all(mut b)?
    }

    fn handle(mut req: http.Request) -> http.Response {
        let res = app.respond(mut req)
        // 401, 404, 429 and so on go out as they are.
        if blust.path(req) != "/messages" || res.status != 200 { return res }
        let found: Option<str> = try count_messages(file, req)
        if found is .Some(text) {
            let out = res
            out.body = .Text(text)
            out
        } else {
            std.sys.Stdio.eprintln("database error")
            http.Response.status(500u16)
        }
    }
}

pub fn main() fails { std.sys.IoError, http.RouteConflict } {
    provide { std.sys.Host } {
        let port = std.num.parse_u16(std.sys.Env.var_non_empty("PORT") ?? "3000") ?? 3000u16
        let file = std.sys.Env.var_non_empty("DB_PATH") ?? "app.db"
        let app = site()
        let built: Option<()> = try app.build()
        if built is .None {
            shut_down(move app)
            return
        }
        provide { Db(move app, move file) } {
            let options = http.ServeOptions { addr: http.ANY_ADDR }
            http.serve_with(port, options, |_ms: u64| -> http.TickAction { http.TickAction.Continue })?
        }
    }
}
```

Log requests in `handle` with `std.sys.Stdio.eprintln`. Keep it this shape: a `return`, a `try` on
one function that does the fallible work, and `defer shut_down(move app)`. Other ways of writing
a layer often fail to compile. The `pg` and `redis` packages ship with Blood too.

`app.inject` skips layers. Test the function that does the database work, with a file in a
temporary directory: `let dir = std.r#test.TempDir.new()?` followed by
`defer std.r#test.TempDir.close_quiet(move dir)`, inside `provide { std.sys.Host }`.

In Docker the server runs as `nobody` and can write only to `/data`: set `DB_PATH=/data/app.db`
and mount a volume there.

## Not available

No HTTP/2, server-side sessions, templates, WebSockets, async handlers or MongoDB.
Say so instead of inventing an API.
