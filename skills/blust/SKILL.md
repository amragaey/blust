---
name: blust
description: Build web apps and APIs with Blust, the Express-style framework for the Blood language. Use when writing or changing code that imports blust.
---
# Building with Blust (read this before writing code)

Blust is an Express-style web framework for **Blood**, a new language. Blood looks like Rust but
is not Rust, and Blust looks like Express but is not Express. Do not guess: copy the patterns
here and in `main.blood`, run the compiler, and fix what it says.

## Work loop

```sh
blood pkg lock   # once, and after changing package.blood
blood check      # types; add --format=json for machine-readable errors
blood test
blood lint
blood run        # serves on PORT, default 3000
```

Done means all of `check`, `test` and `lint` pass and the new behaviour has a test.
For the language itself, run `blood guide`.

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

## Rules that are easy to break

1. **Handlers cannot do I/O.** No printing, files, clock, environment, database or outbound
   requests inside a handler or middleware. Put the data in the state, or do the I/O in a layer
   (below). Read the environment in `main` and keep the values in the state.
2. **No closures as handlers.** Use a named `fn`. Configuration goes in the state.
3. **Changing shared data** needs `std.sync.Mutex`: `state.items.with { mut all => all.push(x) }`.
4. **Strings are owned.** To keep or return one you only borrowed, add `.clone()`.
5. **Name the type when the compiler cannot infer it:** `let x: Option<str> = .None`.
6. **A call that can fail** is `f()?` inside a function marked `fails`, or
   `let x: Option<T> = try f()` to turn the failure into `.None`.
7. **In tests, close the app** as the last line: `app.close()`, or what `main_tests.blood` does
   when the state owns a mutex.
8. **Every dependency needs `caps`** in `package.blood`, and `http` needs the `grants` block.
   Keep both as they are in this template.

## Test without a server

```blood
let res = app.inject(http.TestReq.post("/notes").body_json(r#"{"text":"hi"}"#))
assert res.status == 201
assert blust.text(app.inject(http.TestReq.get("/notes/1"))) == r#"{"id":1,"text":"hi"}"#
```

`http.TestReq` also has `.get/.put/.patch/.delete(path)`, `.header(name, value)`,
`.bearer(token)` and `.body_text(text)`.

## Cells (add only what you use)

Add a `Dep` like the ones in `package.blood`, with `path: "cells/<name>"`, then `blood pkg lock`.

| Package | Use |
|---|---|
| `blust.helmet` | `app.use(blust.helmet.secure)` |
| `blust.cors` | `app.use(blust.cors.open)`, or implement `blust.cors.Config` on the state and use `.guard` |
| `blust.auth` | implement `blust.auth.Bearer` (`fn token(state: Self) -> str`), `app.use(blust.auth.bearer)` |
| `blust.jwt` | implement `blust.jwt.Keys` (`fn secret`), `app.use(blust.jwt.verify)`, read `res.local("sub")` |
| `blust.form` | `blust.form.field(req, "name")` |
| `blust.compress` | `app.after(blust.compress.gzip)` |
| `blust.files` | implement `blust.files.Source` (`fn file(state: Self, path: str) -> Option<str>`) |
| `blust.ratelimit` | implement `blust.ratelimit.Limited`. Also add `Dep { name: "ratelimit", source: .Blood }` |

A trait is implemented like this:

```blood
impl blust.auth.Bearer for State {
    fn token(state: Self) -> str { state.token.clone() }
}
```

`app.use` guards every route. To guard only some paths, wrap the check:

```blood
fn admin_only(req: http.Request, mut res: blust.Res, state: State) {
    if blust.path(req).starts_with("/admin") {
        blust.auth.bearer(req, mut res, state)
    } else {
        res.next()
    }
}
```

## Databases, files, logging: a layer

The layer may do I/O; it hands everything else to the app. Call `app.build()` in `site()`, then:

```blood
layer Shell(move app: blust.App<()>): http.App needs { std.sys.Clock, std.sys.Stdio } {
    fn routes(mut b: http.RouterBuilder) fails { http.RouteConflict } {
        blust.catch_all(mut b)?
    }

    fn handle(mut req: http.Request) -> http.Response {
        let path = blust.path(req)
        let res = app.respond(mut req)   // or do the database work here for some paths
        std.sys.Stdio.eprintln("${res.status} ${path}")
        res
    }
}

pub fn main() fails { std.sys.IoError, http.RouteConflict } {
    provide { std.sys.Host, Shell(site()) } {
        http.serve(3000)?
    }
}
```

A full SQLite example: <https://github.com/amragaey/blust/blob/main/examples/shell/main.blood>.
The `bsqlite`, `pg` and `redis` packages ship with Blood.

## Not available

No TLS or HTTP/2 (use a proxy), sessions, templates, WebSockets, async handlers or MongoDB.
Say so instead of inventing an API.
