# Benchmarks

```sh
sh bench/build.sh
python3 -I bench/run.py        # 5 rounds; writes results/runs.tsv and results/RESULTS.md
python3 -I bench/graphics.py   # redraws docs/assets
```

Same two routes in every server, one core each, 64 keep-alive connections on loopback,
logging off, server order rotated between rounds, medians reported. Response bodies are
checked before load is applied. FastAPI gets a quarter of the requests to keep runs short.

## What the framework itself costs

The published tables compare frameworks. The script also measures plain HTTP libraries
(Blood `http`, Node `http`, Go `net/http`); their rows are in `results/runs.tsv`. In the
2026-12-27 run, Blust served 13% fewer plaintext and 11% fewer JSON requests than Blood's own
`http` package, which it is built on. That gap is what we optimise next.
