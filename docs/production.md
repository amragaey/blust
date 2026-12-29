# Running Blust in production

Blust and Blood are both pre-alpha. Start with something you can afford to restart.

[`examples/server`](../examples/server) is a working starting point: configuration from the
environment, a health check, security headers, gzip, an authenticated route and a Dockerfile.

```sh
docker build -f examples/server/Dockerfile -t blust-server .
docker run -p 8080:8080 -e ADMIN_TOKEN=change-me blust-server
```

## Checklist

- **TLS and HTTP/2:** terminate them in front, at a load balancer or reverse proxy. `blust.tls`
  serves HTTPS directly, but on Blood's unaudited TLS.
- **Bind:** `listen` is loopback only. Containers need `listen_all`.
- **Shutdown:** Ctrl-C and SIGTERM stop accepting and let open requests finish.
- **Crashes:** a runtime trap ends the process. Run it under something that restarts it.
- **Cores:** one process uses one core. With `listen_shared`, start one per core on the same
  port; Linux spreads new connections between them (macOS does not). Each process has its own
  state and its own rate-limit bucket.
- **Secrets:** read them from the environment in `main` and keep them in your state.
- **Limits:** request size and timeouts are the defaults of Blood's `http` package.
- **Logs, databases, outbound calls:** do them in your own layer around `app.respond`, as in
  [`examples/shell`](../examples/shell). Put a slow call there with care: one core serves one
  request at a time.
- **Server-sent events:** run one process, and see [behind a proxy](events.md#behind-a-proxy).
- **Rate limits:** `blust.ratelimit` is one bucket for the whole process, not per client.
