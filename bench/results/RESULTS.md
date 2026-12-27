# Benchmark results

2026-12-27, Apple M4 Max, macOS 15.8.3, loopback, 64 keep-alive connections, one core per server, 5 rounds, medians. Load average at end: 3.1.

## plaintext: `GET /`

| Server | Language | Requests/s (median) | Range | p50 ms | p99 ms | Server CPU cores | RSS MiB | Failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blust | Blood | 240,294 | 235,046–247,812 | 0.24 | 0.48 | 0.92 | 2.2 | 0 |
| Axum | Rust | 227,303 | 224,663–230,124 | 0.27 | 0.38 | 0.99 | 8.7 | 0 |
| Fastify | Node | 161,885 | 161,194–162,860 | 0.38 | 0.75 | 1.07 | 110.6 | 0 |
| Hono | Node | 155,616 | 153,171–158,339 | 0.39 | 0.79 | 1.07 | 101.2 | 0 |
| Gin | Go | 152,964 | 152,432–156,528 | 0.41 | 0.85 | 0.99 | 15.7 | 0 |
| Express | Node | 104,038 | 102,174–104,311 | 0.60 | 1.18 | 1.06 | 98.8 | 0 |
| FastAPI | Python | 21,044 | 20,587–21,667 | 2.98 | 6.04 | 1.00 | 44.3 | 0 |

## json: `GET /users/42`

| Server | Language | Requests/s (median) | Range | p50 ms | p99 ms | Server CPU cores | RSS MiB | Failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blust | Blood | 229,895 | 220,119–235,453 | 0.25 | 0.49 | 0.93 | 2.3 | 0 |
| Axum | Rust | 223,299 | 215,675–226,506 | 0.28 | 0.38 | 0.99 | 12.9 | 0 |
| Fastify | Node | 155,062 | 154,655–156,040 | 0.40 | 0.80 | 1.02 | 114.8 | 0 |
| Gin | Go | 143,988 | 143,586–148,141 | 0.44 | 0.89 | 0.99 | 16.0 | 0 |
| Hono | Node | 142,106 | 137,921–145,184 | 0.44 | 0.87 | 1.02 | 105.1 | 0 |
| Express | Node | 95,371 | 93,962–95,653 | 0.66 | 1.30 | 1.02 | 115.9 | 0 |
| FastAPI | Python | 14,888 | 14,710–15,463 | 4.22 | 8.38 | 1.00 | 44.8 | 0 |

## Startup (process start to first response)

| Server | ms (median) |
| --- | ---: |
| Blust | 14 |
| Axum | 9 |
| Gin | 9 |
| Fastify | 65 |
| Hono | 42 |
| Express | 49 |
| FastAPI | 176 |
