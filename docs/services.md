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

## Name the routes

```blood
enum Route { Add, Read }

let named: blust.Named<(), Route> = blust.Named.new(blust.App.new(()))
named.app.get("/", home) // ordinary routes and middleware go on named.app
named.on(.Post, "/notes", .Add)
named.on(.Get, "/notes/:id", .Read)
let _built: Option<()> = try named.app.build()
```

## Serve them from your layer

```blood
fn handle(mut req: http.Request) -> http.Response {
    named.respond(mut req) { route, req, res =>
        match route {
            .Add => add(req, mut res),
            .Read => read(req, mut res),
        }
    }
}
```

`add` and `read` are ordinary functions that declare what they use, such as
`needs { std.sys.Fs }`, and your layer declares the same. A `match` that misses a route does not
compile. [The full example](../examples/shell) stores notes in SQLite.

## Test them

`named.inject(request) { route, req, res => ... }` runs a request without a server.

## Limits

- `app.listen` cannot serve named routes: it has no closure, so it answers 500. Use your own layer.
- Routers cannot register named routes yet.
