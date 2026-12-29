---
title: "Layers: I/O"
sidebar:
  order: 9
---

Handlers stored in the route table cannot use host services: no database, clock, files, logging or
outbound calls. Do that work in [named routes]({{base}}/guide/services/), served from your own `http.App`
layer.

{{section:template/AGENTS.md#Databases, files, logging}}
