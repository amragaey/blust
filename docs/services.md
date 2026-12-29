# Databases and other services

Needs Blust 0.5.0, which is not released yet.

A handler such as `fn home(req, mut res, state)` cannot read the clock, print, open a file or
query a database. Blood refuses it: a stored `fn` value gets no services. A closure written
directly at a call can use them, so Blust lets you name a route now and do its work later.

```text
registration                              each request
------------                              ------------
named.on(.Get, "/notes/:id", .Read)       your layer's handle(req)
        |                                   |
        v                                   v
  route table                             named.respond(req) { route, req, res => ... }
  "/notes/:id" -> slot 0                    1. match the path
  values[0]   = Route.Read                  2. run middleware
                                            3. named route: call your closure with values[slot]
                                               ordinary route: call its handler
                                            4. run after-hooks
```

## When to use what

| You need | Use |
|---|---|
| Only the request and your state | An ordinary handler: `app.get(path, handler)` |
| A database, a file, the clock or an outbound call | A named route |
| Something around every request, such as access logging | Your layer's `handle`, around `respond` |

## A complete program

Notes in SQLite. This is [`examples/shell`](../examples/shell), which CI tests.

```blood title="package.blood, in deps"
Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
Dep { name: "bsqlite", source: .Blood, caps: [.Clock, .Fs, .Stdio] }
Dep { name: "blust", source: .Git { url: "https://github.com/amragaey/blust.git", tag: "v0.5.0", path: "blust" }, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
```

```blood title="main.blood"
/// A database, a clock and a log: named routes do their I/O in a closure.
namespace shell

@derive(std.Json) struct Note { id: i64, text: str }
@derive(std.Json) struct NewNote { text: str }
enum Route { Add, Read }

fn home(req: http.Request, mut res: blust.Res, state: ()) {
    res.send("POST /notes with {\"text\": ...} to add one, GET /notes/:id to read it\n")
}

fn site() -> blust.Named<(), Route> {
    let named: blust.Named<(), Route> = blust.Named.new(blust.App.new(()))
    named.app.get("/", home)
    named.on(.Post, "/notes", .Add)
    named.on(.Get, "/notes/:id", .Read)
    let _built: Option<()> = try named.app.build()
    named
}

layer Shell(move app: blust.Named<(), Route>, database: str): http.App needs { std.sys.Clock, std.sys.Fs, std.sys.Stdio } {
    fn routes(mut b: http.RouterBuilder) fails { http.RouteConflict } {
        blust.catch_all(mut b)?
    }

    fn handle(mut req: http.Request) -> http.Response {
        let res = app.respond(mut req) { route, req, res =>
            let done: Option<()> = try notes(database, route, req, mut res)
            if done is .None { res.status(500u16) }
        }
        std.sys.Stdio.eprintln("${res.status} ${blust.path(req)}")
        res
    }
}

fn notes(database: str, route: Route, req: http.Request, mut res: blust.Res) needs { std.sys.Fs } fails { bsqlite.Error } {
    let db = bsqlite.Database.open_rw(database)?
    defer db.close()
    let _ = db.exec("create table if not exists notes (id integer primary key, text text not null)")?
    match route {
        .Add => {
            if blust.body<NewNote>(req) is .Some(note) {
                let _ = db.exec_params("insert into notes (text) values (?)", [bsqlite.OwnedVal.text(note.text)])?
                res.status(201u16)
            } else {
                res.status(422u16)
            }
        }
        .Read => {
            let id = std.num.parse_i64(blust.param(req, "id")) ?? 0
            let rows = db.query_params("select id, text from notes where id = ?", [bsqlite.OwnedVal.Int(id)])?
            if rows.cell(0u64, 1u64) is .Some(cell) {
                res.json(Note { id, text: (cell.as_str() ?? "").clone() })
            } else {
                res.status(404u16)
            }
        }
    }
}

pub fn main() fails { std.sys.IoError, http.RouteConflict } {
    provide { std.sys.Host, Shell(site(), "notes.db") } {
        http.serve(3000)?
    }
}
```

```sh
blood run
curl -H 'content-type: application/json' -d '{"text":"first"}' http://127.0.0.1:3000/notes   # 201
curl http://127.0.0.1:3000/notes/1                                                           # {"id":1,"text":"first"}
curl -i http://127.0.0.1:3000/notes/9                                                        # 404
```

## How it behaves

- **The compiler checks the match.** A `match` that misses a route does not compile, and neither
  does a misspelled one. A value you never register with `named.on` is simply never called.
- **Middleware applies.** `app.use` and `app.after` on `named.app` run around named routes. If a
  middleware does not call `res.next()`, your closure does not run.
- **Errors are yours.** Catch them in the closure and set the status; the example answers 500.
- **One request at a time.** A slow query delays the next request. This is not async.
- **State.** `named.close()` closes the app and returns your state, as `app.close()` does. A layer
  that owns state needing cleanup calls it in `defer`.

## Test them

`named.inject(request) { route, req, res => ... }` runs a request without a server or a layer. To
test through your layer, as the example does:

```blood
test "named routes use the database in their closure and the rest go to the app" {
    let database = "/tmp/blust-shell-test-${std.perf.now_ns()}.db"
    provide { std.sys.Host, Shell(site(), database) } {
        assert http.call(.Post, "/notes").status == 422
        assert http.call(.Get, "/notes/1").status == 404
        assert http.call_req(http.TestReq.post("/notes").body_json(r#"{"text":"hi"}"#)).status == 201
        assert blust.text(http.call(.Get, "/notes/1")) == r#"{"id":1,"text":"hi"}"#
        assert http.call(.Get, "/").status == 200
        assert http.call(.Get, "/nope").status == 404
    }
}
```

## Limits

- `app.listen` cannot serve named routes: it has no closure, so it answers 500. Use your own layer.
- Routers cannot register named routes yet. Write the full path in `named.on`.
