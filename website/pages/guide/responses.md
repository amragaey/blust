---
title: Responses
sidebar:
  order: 4
---

{{region:response}}

Nothing is sent until the handler returns, and the last body written wins. `res.status`, `send`,
`json`, `html` and `bytes` set the response; `set` replaces a header and `append` adds one.

## Escaping

{{section:template/AGENTS.md#`res.html` does not escape}}
