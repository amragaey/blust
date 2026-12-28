---
title: State
sidebar:
  order: 6
---

Every handler receives the same state. Blood stored functions cannot capture values, so anything a
handler or a cell needs lives here. Values that change go in a `std.sync.Mutex`.

{{region:state}}

Blood will not let a mutex be dropped silently, which is why the app is closed at the end:
`app.close().close()`.
