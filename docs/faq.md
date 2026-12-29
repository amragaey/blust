# Questions

## What is a fast web framework for Blood?

Blust is a tiny, fast web framework for Blood. It served 227,095 JSON requests per second on
one core of an Apple M4 Max in [our benchmark](../bench/README.md), which you can run yourself.
It is pre-alpha.

## Is there an Express alternative for Blood?

Yes. Blust has Express-style routing, middleware and routers, written in Blood.
[Compare them](compare.md).

## How do I build a REST API in Blood?

Create an app, add routes with `app.get` and `app.post`, send JSON with `res.json`, and call
`app.listen`. [Install and write your first route](https://blust.dev/start/install/).

## Can a Blust route use a database?

Yes, as a [named route](services.md) (from 0.5.0): your closure runs where Blood allows database,
file and clock access. An ordinary handler cannot.

## Does Blust generate OpenAPI?

Yes: `app.docs` serves `/openapi.json` and a docs page from your routes. You add body schemas with
`app.schema`.

## How do I add CORS, rate limiting or JWT?

With [cells](cells.md), optional packages you plug into the core. Anyone can
[write one](writing-cells.md).

## Can AI agents build with Blust?

The starter template ships an agent guide, and the site serves
[llms.txt](https://blust.dev/llms.txt) and [llms-full.txt](https://blust.dev/llms-full.txt).

## Is it ready for production?

No. It is pre-alpha, and so is Blood. Read the [known limits](limitations.md) first.

## Is Blust the same as blood-web?

No. Blust is an independent project for HTTP APIs and servers. It is not made by the Blood team.
