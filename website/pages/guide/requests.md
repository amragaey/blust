---
title: Requests
sidebar:
  order: 3
---

{{region:request}}

`blust.body<T>` checks the content type, so a cross-site `text/plain` form post is never read as JSON.
For form posts, use the [form cell]({{base}}/cells/form/).
