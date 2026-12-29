# Blust compared with Express, Axum and FastAPI

Blust is a tiny, fast web framework for the **Blood** programming language (bloodlang).
This page helps you decide whether it fits, including when it does not.

| | Blust | Express | Axum | FastAPI |
|---|---|---|---|---|
| Language | Blood | JavaScript (Node) | Rust | Python |
| JSON requests/s, one core | 227,095 | 94,522 | 219,631 | 14,634 |
| p99 latency | 0.49 ms | 1.31 ms | 0.39 ms | 8.58 ms |
| Memory | 2.2 MiB | 113.2 MiB | 12.4 MiB | 44.8 MiB |
| Maturity | Pre-alpha | Mature | Mature | Mature |

Measured on 2026-12-27 on one Apple M4 Max over loopback, with small routes and no database.
Your app will differ. [Method and raw data](../bench/README.md).

## An Express alternative for Blood

If you know Express, you know most of Blust: `app.get`, `app.post`, `app.use`, routers,
`blust.param` and `res.send`. The difference is the language: Blust apps are written in Blood and
compile to one native binary. [Coming from Express](https://blust.dev/project/express/) shows the
mapping.

Stay with Express if you need npm's libraries, or anything Blust lacks (below).

## Blust and Axum

Axum is a Rust framework, so choosing Blust over it means choosing Blood over Rust. In our
benchmark the two are close on throughput, Axum has the better p99 and Blust uses less memory.

Stay with Axum if you need async handlers, HTTP/2, WebSockets or a production track record.

## Blust and FastAPI

FastAPI derives validation and API docs from your types. Blust serves `/openapi.json` from your
routes, but you write the body schemas yourself and nothing validates requests against them.

## What Blust does not have yet

No database access inside ordinary handlers (use [named routes](services.md)), no server-side
sessions, templates, WebSockets or HTTP/2.
HTTPS and signed-cookie sessions are cells.
See [known limits](limitations.md).
