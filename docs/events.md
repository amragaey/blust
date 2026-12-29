# Server-sent events

Needs Blust 0.5.0, which is not released yet.

Server-sent events keep a request open and push messages to the client, one way, over plain HTTP.
Browsers read them with `EventSource`. Use them for notifications, progress and live feeds. The
`blust.sse` cell adds them without changing your handlers' shape.

```text
client A   GET /events    -> handler: subscribe(res, "messages")   connection stays open
client B   POST /messages -> handler: publish(res, "messages", text)
                              client A receives:  data: <text>
```

## Add it

```blood title="package.blood, in deps"
Dep { name: "blust.sse", source: .Git { url: "https://github.com/amragaey/blust.git", tag: "v0.5.0", path: "cells/sse" }, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
```

## A complete program

This is [`examples/events`](../examples/events), which CI tests.

```blood title="main.blood"
/// Server-sent events with `blust.sse`.
/// `curl -N http://127.0.0.1:3000/events` in one terminal, then
/// `curl -d hello http://127.0.0.1:3000/messages` in another.
namespace events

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

```sh
curl -N http://127.0.0.1:3000/events                 # terminal 1: waits for messages
curl -d hello http://127.0.0.1:3000/messages         # terminal 2: terminal 1 prints "data: hello"
```

In a browser:

```js
const events = new EventSource('/events')
events.onmessage = (message) => console.log(message.data)
```

## How it behaves

- `subscribe` takes effect only when the response status is 200. Run `app.use` authentication as
  usual: a refused request gets the refusal and no stream.
- `publish` sends after the handler returns. Publishing to a topic nobody follows does nothing.
- Messages may hold line breaks and non-ASCII text.
- Messages are not stored. A client that connects later, or reconnects, misses earlier ones.
- A client that stops reading is disconnected once its queue passes 256 KiB.

## Limits

- **One process.** Subscribers live in memory. With several processes, a message reaches only the
  clients of the process that published it.
- **Stopping.** Ctrl-C ends the process at once and cuts open streams. Blood 0.0.26 cannot build the
  graceful version of this server ([blood#10445](https://github.com/anomalyco/blood/issues/10445)).
- **Not with `blust.tls`.** `blust.sse.listen` and `blust.tls.listen` are both ways of serving the
  app, and you call one. For HTTPS, use a proxy.
- Only unnamed `message` events: no event names, ids or replay.
- A message with control characters other than tab, line feed and carriage return is not sent.

## Behind a proxy

The response carries `X-Accel-Buffering: no`, which tells nginx not to buffer it. Raise the proxy's
read timeout, or publish a small message from time to time, so an idle stream is not closed.
