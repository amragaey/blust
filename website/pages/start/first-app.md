---
title: Your first app
sidebar:
  order: 2
---

An app is a state value, some handlers and a route table.

## State

{{region:state}}

## Handlers

A handler takes the request, the response to fill in, and the state.

{{region:routing}}

## Routes and middleware

{{region:app}}

## Serve it

```blood
pub fn main() {
    provide { std.sys.Host } {
        let app = app()
        let served: Option<()> = try app.listen(3000u16)
        app.close().close()
        if served is .None { std.sys.Stdio.eprintln("could not listen") }
    }
}
```

`listen` binds to 127.0.0.1. Use `listen_all` in a container.

Next: [routing]({{base}}/guide/routing/).
