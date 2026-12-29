# Security

Blust and Blood are both pre-alpha. Do not protect real data with them yet.

## Report a problem

Use [private vulnerability reporting](https://github.com/amragaey/blust/security/advisories/new),
not a public issue. Only the latest release gets fixes.

## Known limits

- **Unaudited cryptography.** `blust.auth` compares secrets with Blood's `std.crypto`, and
  `blust.jwt` verifies tokens with Blood's `jwt` package. Neither has been audited.
- **Broad grants.** Blood's `http` package requires `Net`, `Process`, `Fs`, `Clock`, `Random` and
  `Scheduler`, so anything built on it, Blust and its cells included, must be granted all six. The
  grant is wider than what Blust itself uses. Pin a tag and read what you install.
- **TLS.** `blust.tls` uses Blood's TLS, which is unaudited. Terminate TLS in a proven proxy.
- **Events.** Anyone who can reach a route that calls `blust.sse.subscribe` receives that topic.
  Guard it with middleware, and choose topics from your own values, not from unchecked input.
- **Sessions.** `blust.session` signs cookies but does not encrypt them or revoke them.
