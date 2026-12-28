---
title: "Layers: I/O"
sidebar:
  order: 9
---

Handlers stored in the route table cannot use host services: no database, clock, files, logging or
outbound calls. Do that work in your own `http.App` layer, which calls `app.respond`.

{{section:template/AGENTS.md#Databases, files, logging}}
