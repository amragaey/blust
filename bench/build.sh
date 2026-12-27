#!/bin/sh
# Builds every server in bench/. Needs blood 0.0.25, go, cargo, node+npm, python3 and clang.
# Point GO and CARGO at specific toolchains if they are not on PATH.
set -eu
B=$(cd "$(dirname "$0")" && pwd)
ROOT=$(dirname "$B")
command -v blood >/dev/null || . "$ROOT/.toolchain/env.sh"
GO=${GO:-$([ -x "$B/.deps/go/bin/go" ] && echo "$B/.deps/go/bin/go" || echo go)}
[ -x "$B/.deps/rust/bin/cargo" ] && PATH="$B/.deps/rust/bin:$PATH"
export GOPATH="$B/.deps/gopath" GOCACHE="$B/.deps/gocache" GOMODCACHE="$B/.deps/gomod" CARGO_HOME="$B/.deps/cargo"
mkdir -p "$B/.deps/bin"
(cd "$ROOT" && blood pkg fetch && blood build --release benchblust.main -o "$B/.deps/bin/blust" \
  && blood build --release benchraw.main -o "$B/.deps/bin/blood-raw")
(cd "$B/go" && "$GO" mod tidy && "$GO" build -trimpath -ldflags='-s -w' -o ../.deps/bin/go-stdlib ./stdlib \
  && "$GO" build -trimpath -ldflags='-s -w' -o ../.deps/bin/go-gin ./gin)
(cd "$B/rust" && cargo build --release)
(cd "$B/node" && npm install --ignore-scripts --no-audit --no-fund)
(cd "$B/python" && { [ -d .venv ] || python3 -m venv .venv; } && .venv/bin/pip install -q -r requirements.txt)
