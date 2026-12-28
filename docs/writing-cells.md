# Write a cell

A **cell** is an optional package that plugs into Blust's core. Anyone can write one, and nothing
in the core has to change.

## Pick the shape

| Your cell | How apps use it |
|---|---|
| Changes requests or responses (middleware) | `app.use(blust.yours.name)` or `app.after(...)` |
| Parses, checks or formats data | a function called inside a handler |
| Needs a database, files, network, clock or logging | a function the app calls from [its own layer](https://blust.dev/guide/layers/) |

Handlers stored in the route table cannot use host services, so neither can middleware.

## Before you start

[Open an issue](https://github.com/amragaey/blust/issues/new) with the name, what it does and the
line a user would write. We agree on the shape before you spend time on it.

## Three files

A cell lives in `cells/<name>/`. Its package name and namespace must both be `blust.<name>`
(lower case, no hyphens). This example is called `stamp`.

`cells/stamp/package.blood`:

```blood
Package {
    name: "blust.stamp"
    version: "0.1.0"
    deps: [
        Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
        Dep { name: "blust", caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
    ]
}
```

`cells/stamp/stamp.blood`:

```blood
/// Names your service on every response. Implement `Named`, then `app.use(blust.stamp.add)`.
namespace blust.stamp

/// Gives `add` the name to send.
pub trait Named {
    fn service(state: Self) -> str
}

/// Sets `x-service` and carries on.
pub fn add<S: Named + ?Discard>(req: http.Request, mut res: blust.Res, state: S) {
    res.set("x-service", state.service())
    res.next()
}
```

`cells/stamp/stamp_tests.blood`:

```blood
namespace blust.stamp

@derive(Copy)
struct Site {}

impl Named for Site {
    fn service(state: Self) -> str { "notes" }
}

fn home(req: http.Request, mut res: blust.Res, state: Site) {
    res.send("hi")
}

test "names the service" {
    let app = blust.App.new(Site {})
    app.use(add)
    app.get("/", home)
    assert app.inject(http.TestReq.get("/")).header("x-service") == .Some("notes")
    let _ = app.close()
}
```

Stored functions cannot capture values, so settings come from a trait on the app's state, as above.

## Check it

From the repository root, with [Blood v0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25):

```sh
blood pkg lock
blood check && blood lint && blood test
```

Commit `package.lock` if it changed. CI picks up any folder in `cells/` by itself.

## Using another package

A cell may wrap someone else's library. Pin it to a tag, for example:

```blood
Dep { name: "shape", source: .Git { url: "https://github.com/bitblood/shape.git", tag: "v0.3.0", path: "pkg/shape" } }
```

- Its license must allow reuse (MIT, Apache-2.0 or similar).
- List the capabilities it asks for in your pull request. Fewer is better.
- Say who maintains it.

## Open the pull request

- [ ] Every public item has a `///` comment; the file starts with one saying what the cell does and
      how to use it. The website builds the cell's page from these.
- [ ] A test for what it allows, and one for what it refuses, if it refuses anything.
- [ ] A row in the tables in [cells.md](cells.md).
- [ ] No host services in a handler, and no secrets in the code.

See [the flow](../CONTRIBUTING.md) for branches and review. A merged cell can be installed from the
next release tag.

## Keeping it in your own repository

You don't have to move your code here. Publish it under your own name and open a pull request
that adds it to the community list in [cells.md](cells.md). You maintain it; we link to it.
