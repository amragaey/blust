---
title: Middleware
sidebar:
  order: 5
---

Middleware is a handler added with `app.use`. It runs for every matched request, in order.

{{region:middleware}}

- Call `res.next()` to continue. Without it, what you wrote is the response.
- `res.put` and `res.local` pass a value to later handlers in the same request.
- `app.after` runs once the response is written.

Ready-made middleware is packaged as [cells]({{base}}/cells/overview/).
