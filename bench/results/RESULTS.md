# Benchmark results

2026-12-27, Apple M4 Max, macOS 15.8.3, loopback, 64 keep-alive connections, one core per server, 5 rounds, medians. Load average at end: 3.4.

## plaintext: `GET /`

| Server | Language | Requests/s (median) | Range | p50 ms | p99 ms | Server CPU cores | RSS MiB | Failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blust | Blood | 240,745 | 234,964–243,651 | 0.24 | 0.48 | 0.92 | 2.2 | 0 |
| Axum | Rust | 221,420 | 204,301–224,795 | 0.27 | 0.41 | 0.99 | 9.0 | 0 |
| Fastify | Node | 161,404 | 157,946–162,285 | 0.38 | 0.76 | 1.07 | 111.9 | 0 |
| Gin | Go | 154,716 | 153,344–155,175 | 0.41 | 0.86 | 0.99 | 15.8 | 0 |
| Hono | Node | 152,510 | 150,185–153,983 | 0.40 | 0.80 | 1.07 | 103.0 | 0 |
| Express | Node | 103,685 | 103,221–104,936 | 0.60 | 1.18 | 1.06 | 98.6 | 0 |
| FastAPI | Python | 20,523 | 20,292–21,086 | 3.04 | 6.17 | 1.00 | 44.2 | 0 |

## json: `GET /users/42`

| Server | Language | Requests/s (median) | Range | p50 ms | p99 ms | Server CPU cores | RSS MiB | Failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blust | Blood | 227,095 | 213,793–230,575 | 0.25 | 0.49 | 0.93 | 2.2 | 0 |
| Axum | Rust | 219,631 | 215,268–221,160 | 0.28 | 0.39 | 0.99 | 12.4 | 0 |
| Fastify | Node | 153,002 | 142,532–154,529 | 0.40 | 0.81 | 1.01 | 117.4 | 0 |
| Gin | Go | 144,036 | 142,733–145,851 | 0.44 | 0.90 | 0.99 | 16.1 | 0 |
| Hono | Node | 139,929 | 137,442–141,337 | 0.44 | 0.88 | 1.02 | 106.9 | 0 |
| Express | Node | 94,522 | 93,109–95,919 | 0.66 | 1.31 | 1.02 | 113.2 | 0 |
| FastAPI | Python | 14,634 | 14,403–15,008 | 4.29 | 8.58 | 1.00 | 44.8 | 0 |

## Startup (process start to first response)

Median of 50 warm starts, retrying every 0.2 ms.

| Server | ms (median) |
| --- | ---: |
| Blust | 2.4 |
| Axum | 2.5 |
| Gin | 5.0 |
| Fastify | 57.2 |
| Hono | 36.3 |
| Express | 44.3 |
| FastAPI | 166.6 |
