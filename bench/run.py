#!/usr/bin/env python3
"""Loopback comparison: same two routes, one core per server, keep-alive, logging off.

usage: python3 -I bench/run.py [rounds] [requests] [connections]
       python3 -I bench/run.py --startup    # re-time startup only, keeping the other results
The report tables list frameworks; plain HTTP libraries are still recorded in runs.tsv.
Build the servers first with `sh bench/build.sh`. Writes bench/results/{runs.tsv,RESULTS.md}.
"""
import json, os, platform, random, socket, statistics as st, subprocess, sys, time, urllib.request

B = os.path.dirname(os.path.abspath(__file__))
STARTUP_ONLY = "--startup" in sys.argv
ARGS = [a for a in sys.argv[1:] if a != "--startup"]
ROUNDS = int(ARGS[0]) if ARGS else 5
N = int(ARGS[1]) if len(ARGS) > 1 else 200_000
CONNS = int(ARGS[2]) if len(ARGS) > 2 else 64
STARTS = 50  # launches per server for the startup median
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

def first_response(cmd, env, cwd):
    """Milliseconds from starting the process to its first 200, retrying every 0.2 ms."""
    t0 = time.perf_counter()
    p = subprocess.Popen(cmd, cwd=cwd, env={**os.environ, **env}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        while True:
            try:
                with socket.create_connection(("127.0.0.1", 18090), 1) as c:
                    c.sendall(b"GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
                    if c.recv(64).startswith(b"HTTP/1.1 200"):
                        return (time.perf_counter() - t0) * 1000
            except OSError:
                pass
            if p.poll() is not None or time.perf_counter() - t0 > 20:
                sys.exit(f"{cmd[0]} did not start")
            time.sleep(0.0002)
    finally:
        p.kill()
        p.wait()

def startup_medians():
    """Median of STARTS launches each, after three unmeasured ones to warm the file cache."""
    samples = {s[0]: [] for s in SERVERS}
    for i in range(STARTS + 3):
        # Shuffled, not rotated: rotation would always put the same server after the heaviest one.
        for name, _, cmd, env, cwd, _ in random.sample(SERVERS, len(SERVERS)):
            ms = first_response(cmd, env, cwd)
            if i >= 3:
                samples[name].append(ms)
    return {name: st.median(v) for name, v in samples.items()}

def startup_table(medians):
    lines = ["## Startup (process start to first response)", "",
             f"Median of {STARTS} warm starts, retrying every 0.2 ms.", "", "| Server | ms (median) |", "| --- | ---: |"]
    return lines + [f"| {name} | {medians[name]:.1f} |" for name, *_ in FRAMEWORKS]

if up():
    sys.exit("port 18090 is already in use")

startups = startup_medians()
if STARTUP_ONLY:
    tsv, report = f"{B}/results/runs.tsv", f"{B}/results/RESULTS.md"
    lines = open(tsv).read().splitlines()
    head = lines[0].split("\t")
    for i in range(1, len(lines)):
        cells = lines[i].split("\t")
        cells[head.index("startup_ms")] = str(startups[cells[head.index("server")]])
        lines[i] = "\t".join(cells)
    open(tsv, "w").write("\n".join(lines) + "\n")
    kept = open(report).read().split("## Startup")[0]
    open(report, "w").write(kept + "\n".join(startup_table(startups)) + "\n")
    print("\n".join(startup_table(startups)))
    sys.exit(0)
subprocess.run(["clang", "-O2", "-o", f"{BIN}/load", f"{B}/load.c", "-lpthread"], check=True)

rows = []
for rnd in range(ROUNDS):
    k = rnd * 3 % len(SERVERS)  # rotate so no server always runs first
    for name, lang, cmd, env, cwd, n in SERVERS[k:] + SERVERS[:k]:
        p = subprocess.Popen(cmd, cwd=cwd, env={**os.environ, **env},
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            t0 = time.time()
            while not up():
                if p.poll() is not None or time.time() - t0 > 20:
                    sys.exit(f"{name} did not start")
                time.sleep(0.005)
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
                                 load_cores=float(out[6]), server_cores=round(cores, 2), rss_mib=rss / 1024, startup_ms=startups[name]))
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
md += startup_table(startups)
open(f"{B}/results/RESULTS.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))
