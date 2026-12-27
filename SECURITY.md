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
- **No TLS.** Terminate it in a proxy.
