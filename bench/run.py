#!/usr/bin/env python3
"""Loopback comparison: same two routes, one core per server, keep-alive, logging off.

usage: python3 -I bench/run.py [rounds] [requests] [connections]
The report tables list frameworks; plain HTTP libraries are still recorded in runs.tsv.
Build the servers first with `sh bench/build.sh`. Writes bench/results/{runs.tsv,RESULTS.md}.
"""
import json, os, platform, statistics as st, subprocess, sys, time, urllib.request

B = os.path.dirname(os.path.abspath(__file__))
ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 5
N = int(sys.argv[2]) if len(sys.argv) > 2 else 200_000
CONNS = int(sys.argv[3]) if len(sys.argv) > 3 else 64
BIN, NODE = f"{B}/.deps/bin", f"{B}/node"
URL = "http://127.0.0.1:18090"

# name, language, command, extra environment, working directory, requests
SERVERS = [
    ("Blust", "Blood", [f"{BIN}/blust"], {}, B, N),
    ("Blood http (no framework)", "Blood", [f"{BIN}/blood-raw"], {}, B, N),
    ("Axum", "Rust", [f"{B}/rust/target/release/blustbench"], {}, B, N),
    ("Go net/http", "Go", [f"{BIN}/go-stdlib"], {"GOMAXPROCS": "1"}, B, N),
    ("Gin", "Go", [f"{BIN}/go-gin"], {"GOMAXPROCS": "1"}, B, N),
    ("Fastify", "Node", ["node", "fastify.js"], {"NODE_ENV": "production"}, NODE, N),
    ("Hono", "Node", ["node", "hono.js"], {"NODE_ENV": "production"}, NODE, N),
    ("Express", "Node", ["node", "express.js"], {"NODE_ENV": "production"}, NODE, N),
    ("Node http (no framework)", "Node", ["node", "http.js"], {"NODE_ENV": "production"}, NODE, N),
    ("FastAPI", "Python", [f"{B}/python/.venv/bin/uvicorn", "main:app", "--port", "18090", "--no-access-log",
                           "--log-level", "warning", "--loop", "uvloop", "--http", "httptools"],
     {}, f"{B}/python", N // 4),
]
# Measured too, but left out of the tables: these are HTTP libraries, not frameworks.
BASELINES = {"Blood http (no framework)", "Node http (no framework)", "Go net/http"}
FRAMEWORKS = [s for s in SERVERS if s[0] not in BASELINES]
ROUTES = [("plaintext", "/", b"Hello, World!"), ("json", "/users/42", b'{"id":42,"name":"Ada"}')]

def get(path):
    with urllib.request.urlopen(URL + path, timeout=2) as r:
        return r.read().strip()

def cpu_seconds(pid):
    """CPU time used so far by the server process."""
    parts = subprocess.check_output(["ps", "-o", "time=", "-p", str(pid)], text=True).strip().split(":")
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(parts)))

def up():
    try:
        get("/")
        return True
    except OSError:
        return False

if up():
    sys.exit("port 18090 is already in use")
subprocess.run(["clang", "-O2", "-o", f"{BIN}/load", f"{B}/load.c", "-lpthread"], check=True)

rows = []
for rnd in range(ROUNDS):
    k = rnd * 3 % len(SERVERS)  # rotate so no server always runs first
    for name, lang, cmd, env, cwd, n in SERVERS[k:] + SERVERS[:k]:
        t0 = time.time()
        p = subprocess.Popen(cmd, cwd=cwd, env={**os.environ, **env},
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            while not up():
                if p.poll() is not None or time.time() - t0 > 20:
                    sys.exit(f"{name} did not start")
                time.sleep(0.005)
            startup = (time.time() - t0) * 1000
            for route, path, want in ROUTES:
                got = get(path)
                if got.replace(b" ", b"") != want.replace(b" ", b""):
                    sys.exit(f"{name} {path}: unexpected body {got!r}")
                load = [f"{BIN}/load", "18090", path, str(CONNS)]
                subprocess.run(load + ["5000"], check=True, capture_output=True)
                cpu, wall = cpu_seconds(p.pid), time.time()
                out = subprocess.run(load + [str(n)], check=True, capture_output=True, text=True).stdout.split()
                cores = (cpu_seconds(p.pid) - cpu) / (time.time() - wall)
                rss = int(subprocess.check_output(["ps", "-o", "rss=", "-p", str(p.pid)]))
                rows.append(dict(server=name, lang=lang, route=route, round=rnd + 1, rps=float(out[0]),
                                 p50=float(out[1]), p99=float(out[3]), failed=int(out[4]), non2xx=int(out[5]),
                                 load_cores=float(out[6]), server_cores=round(cores, 2), rss_mib=rss / 1024, startup_ms=startup))
        finally:
            p.terminate()
            p.wait(timeout=10)
    print(f"round {rnd + 1}/{ROUNDS} done", flush=True)

os.makedirs(f"{B}/results", exist_ok=True)
with open(f"{B}/results/runs.tsv", "w") as f:
    f.write("\t".join(rows[0]) + "\n")
    f.writelines("\t".join(str(v) for v in r.values()) + "\n" for r in rows)

chip = subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
md = ["# Benchmark results", "",
      f"{time.strftime('%Y-%m-%d')}, {chip}, macOS {platform.mac_ver()[0]}, loopback, "
      f"{CONNS} keep-alive connections, one core per server, {ROUNDS} rounds, medians. "
      f"Load average at end: {os.getloadavg()[0]:.1f}.", ""]
for route, path, _ in ROUTES:
    md += [f"## {route}: `GET {path}`", "",
           "| Server | Language | Requests/s (median) | Range | p50 ms | p99 ms | Server CPU cores | RSS MiB | Failed |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    table = []
    for name, lang, *_ in FRAMEWORKS:
        r = [x for x in rows if x["server"] == name and x["route"] == route]
        m = lambda key: st.median(x[key] for x in r)
        v = [x["rps"] for x in r]
        table.append((m("rps"), f"| {name} | {lang} | {m('rps'):,.0f} | {min(v):,.0f}–{max(v):,.0f} | "
                      f"{m('p50'):.2f} | {m('p99'):.2f} | {m('server_cores'):.2f} | {m('rss_mib'):.1f} | "
                      f"{sum(x['failed'] + x['non2xx'] for x in r)} |"))
    md += [line for _, line in sorted(table, reverse=True)] + [""]
md += ["## Startup (process start to first response)", "", "| Server | ms (median) |", "| --- | ---: |"]
for name, *_ in FRAMEWORKS:
    md.append(f"| {name} | {st.median(x['startup_ms'] for x in rows if x['server'] == name):.0f} |")
open(f"{B}/results/RESULTS.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))
