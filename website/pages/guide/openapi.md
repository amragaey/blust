---
title: OpenAPI
sidebar:
  order: 8
---

{{region:openapi}}

`/openapi.json` lists paths, methods and path parameters. Bodies are only the ones you describe with
`app.schema`; they document the API and do not validate requests. Middleware runs first, so an auth
check also guards the docs.
