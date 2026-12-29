# Working on Blust itself

To build an app *with* Blust, read [template/AGENTS.md](template/AGENTS.md) instead.
Contribution flow: [CONTRIBUTING.md](CONTRIBUTING.md). Adding a cell:
[docs/writing-cells.md](docs/writing-cells.md).

## Commands

The Blood version is pinned in `workspace.blood` and checked by checksum in CI.

```sh
blood pkg fetch
blood check && blood lint && blood test
blood run greet.main                      # a server on loopback
cd website && npm ci --ignore-scripts && npm run build
```

Done means all of the above pass with no lint findings and new behaviour has a test.

## Where things are

| Path | What it holds |
|---|---|
| `blust/app.blood`, `methods.blood`, `router.blood`, `not_found.blood` | Registering routes and middleware |
| `blust/request.blood`, `response.blood` | What a handler reads and writes |
| `blust/serve.blood`, `layer.blood` | Dispatch, listening, and serving from your own layer |
| `blust/docs.blood` | `/openapi.json` and the docs page |
| `cells/<name>/` | One optional package each |
| `template/` | The starter app users copy; its agent guide is also `skills/blust/SKILL.md` |
| `examples/` | Runnable apps; `examples/guide` holds the samples the website shows |
| `bench/` | Benchmarks behind every published number |
| `website/` | blust.dev, built from the files above |

## Writing Blood

Follow the [Blood style guide](https://github.com/anomalyco/blood/blob/HEAD/docs/style.md).
`blood-lint.json` turns on its naming lint. In this repo:

- `pub` on everything exported, `priv` on everything else.
- Every public item has a `///` comment; the website is built from them.
- Keep the core small. What not every app needs belongs in a cell.
- Handlers cannot use host services. Do not work around that; use a layer.

## Rules

- `main` is protected: branch, open a pull request, merge when `test` passes.
- `template/AGENTS.md` and `skills/blust/SKILL.md` must stay identical below the skill header (CI checks).
- Never publish a number without the script in `bench/` that produced it.
- If Blood refuses something confusing or has a bug, report it upstream with the version, the
  exact command and a small reproduction.
