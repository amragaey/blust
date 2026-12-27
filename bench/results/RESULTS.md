# Benchmark results

2026-12-26, Apple M4 Max, macOS 15.8.3, loopback, 64 keep-alive connections, one core per server, 5 rounds, medians. Load average at end: 3.3.

## plaintext: `GET /`

| Server | Language | Requests/s (median) | Range | p50 ms | p99 ms | Server CPU cores | RSS MiB | Failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blust | Blood | 242,458 | 235,314–246,351 | 0.24 | 0.48 | 0.92 | 2.3 | 0 |
| Axum | Rust | 221,807 | 190,992–223,372 | 0.27 | 0.42 | 0.98 | 10.2 | 0 |
| Fastify | Node | 158,528 | 152,681–160,498 | 0.38 | 0.77 | 1.07 | 109.4 | 0 |
| Hono | Node | 154,205 | 148,358–156,189 | 0.39 | 0.78 | 1.07 | 103.6 | 0 |
| Gin | Go | 150,098 | 146,585–154,673 | 0.42 | 0.90 | 0.99 | 15.6 | 0 |
| Express | Node | 102,329 | 99,133–104,374 | 0.60 | 1.18 | 1.06 | 101.7 | 0 |
| FastAPI | Python | 20,144 | 19,956–20,505 | 3.11 | 6.32 | 0.99 | 44.6 | 0 |

## json: `GET /users/42`

| Server | Language | Requests/s (median) | Range | p50 ms | p99 ms | Server CPU cores | RSS MiB | Failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blust | Blood | 227,960 | 219,083–234,299 | 0.25 | 0.49 | 0.93 | 2.3 | 0 |
| Axum | Rust | 218,086 | 203,602–219,439 | 0.28 | 0.38 | 0.99 | 13.0 | 0 |
| Fastify | Node | 151,277 | 139,350–155,237 | 0.41 | 0.81 | 1.01 | 112.4 | 0 |
| Gin | Go | 144,579 | 136,737–145,803 | 0.43 | 0.90 | 0.99 | 16.0 | 0 |
| Hono | Node | 141,356 | 136,806–147,534 | 0.44 | 0.87 | 1.03 | 108.0 | 0 |
| Express | Node | 93,961 | 92,353–95,977 | 0.66 | 1.30 | 1.01 | 116.6 | 0 |
| FastAPI | Python | 14,339 | 14,222–14,519 | 4.37 | 8.69 | 1.00 | 45.1 | 0 |

## Startup (process start to first response)

| Server | ms (median) |
| --- | ---: |
| Blust | 11 |
| Axum | 8 |
| Gin | 8 |
| Fastify | 61 |
| Hono | 42 |
| Express | 53 |
| FastAPI | 181 |
