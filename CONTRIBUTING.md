# Contributing to Blust

Thanks for being here this early.

## The flow

`main` is locked. Nobody pushes to it directly, maintainers included.

1. **Open an issue first** for any new feature. We agree on the shape before you write it.
   Small bug fixes and typos can go straight to a pull request.
2. **Branch** from `main`: `feat/router-mount`, `fix/query-decoding`, `docs/quickstart`.
3. **Write the test**, then the code.
4. **Open a pull request** that says `Closes #123`. CI must be green and every review thread
   resolved.
5. We **squash merge**, so the pull request title becomes the commit message.

## Add a cell

The easiest way to contribute: [Write a cell](docs/writing-cells.md).

## Run it locally

Install [Blood v0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26), then:

```sh
blood pkg fetch
blood check && blood lint && blood test
```

## What we say yes to

- It reads like something a web developer would guess.
- It costs nothing for people who don't use it.
- It has a test.
- It does not make the README claim something we haven't measured.

## Performance changes

Run `sh bench/build.sh && python3 -I bench/run.py` on the same machine before and after, and
paste both JSON tables into the pull request.

## Security

Please report vulnerabilities through GitHub's private security advisories, not public issues.

## CI

CI runs on Linux only for now. If you work on macOS, run `blood test` there before you open a pull request.

## Website

The site in `website/` is built from this repository: the README, `docs/`, the agent guide, the
examples and `///` comments. Guide samples live in `examples/guide`, so `blood test` checks them.
Every public item needs a `///` comment.

```sh
cd website && npm ci --ignore-scripts && npm run build   # or: npm run dev
```
