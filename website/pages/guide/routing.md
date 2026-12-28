---
title: Routing
sidebar:
  order: 1
---

{{region:routing}}

`app.get`, `post`, `put`, `patch`, `delete`, `head` and `options` register a route. Parameters are
written `:id` or `{id}`; read them with `blust.param(req, "id")`, which gives a string.

A path that matches no route is a 404. A known path with the wrong method is a 405.
To write your own 404:

{{region:errors}}

Register it with `app.not_found(lost)`.
