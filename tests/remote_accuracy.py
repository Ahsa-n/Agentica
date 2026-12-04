"""
Accuracy of the remote (WinRM) PowerShell scripts: runs the exact scripts on this PC and compares their NUMBERS
with psutil, under a known CPU load and a network download. (tests/remote_scripts.py checks shapes only.)

    python tests/remote_accuracy.py

Windows only. Uses powershell.exe locally (the same path as AGENTICA_DEV's loopback transport); nothing remote.
"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import httpx    # noqa: E402
import psutil   # noqa: E402

from hosts import PS  # noqa: E402

results: list[tuple[bool, str]] = []


def check(ok: bool, name: str, detail: str) -> None:
    results.append((ok, name))
    print(f"{'PASS' if ok else 'FAIL'}  {name:<34} {detail}")


def run_ps(key: str, **params) -> dict:
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8-sig") as f:
        f.write(PS[key])
        path = f.name
    args = [x for k, v in params.items() for x in (f"-{k}", str(v))]
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", path, *args],
                           capture_output=True, text=True, timeout=120)
    finally:
        os.unlink(path)
    if not r.stdout.strip():
        raise RuntimeError(f"{key}: {r.stderr.strip()[:300]}")
    return json.loads(r.stdout)


def burn(stop_at: float) -> None:
    x = 0
    while time.time() < stop_at:
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF


def psutil_cpu_during(seconds: float) -> float:
    return psutil.cpu_percent(interval=seconds)


def main() -> None:
    logical = psutil.cpu_count(logical=True)
    n = max(1, logical // 2)
    print(f"{logical} logical CPUs; loading {n} of them for the CPU checks\n")

    # ---- idle baseline: a remote 0% must mean idle, not "could not measure"
    m = run_ps("metrics")
    check(m["cpu_percent"] is not None, "metrics: cpu is reported", f"cpu={m['cpu_percent']}")

    # ---- CPU under a known load (n of `logical` cores busy -> about n/logical*100 %)
    stop = time.time() + 30
    procs = [mp.Process(target=burn, args=(stop,), daemon=True) for _ in range(n)]
    for p in procs:
        p.start()
    time.sleep(2)
    expected = n / logical * 100
    ref = psutil_cpu_during(1.0)
    m = run_ps("metrics")
    ref2 = psutil_cpu_during(1.0)
    local = (ref + ref2) / 2
    check(abs(m["cpu_percent"] - local) <= 15, "metrics: cpu % under load",
          f"remote {m['cpu_percent']}%  psutil {local:.1f}%  (expected ~{expected:.0f}%)")
    s = run_ps("snapshot")
    check(abs(s["cpu"]["percent"] - local) <= 15, "snapshot: cpu % under load", f"remote {s['cpu']['percent']}%")
    top = s.get("top_cpu_processes") or []
    burners = [t for t in top if "python" in t["name"].lower()]
    per = 100 / logical
    check(bool(burners) and all(abs(b["cpu_percent"] - per) <= per * 0.5 for b in burners[:n]),
          "snapshot: busiest processes", f"{[(t['name'], t['cpu_percent']) for t in top[:4]]}  (each burner ~{per:.1f}%)")
    tp = run_ps("top_processes", sort_by="cpu", limit=5)["processes"]
    check(any("python" in t["name"].lower() and abs(t["cpu_percent"] - per) <= per * 0.5 for t in tp),
          "top_processes: cpu sort", f"{[(t['name'], t['cpu_percent']) for t in tp[:4]]}")
    pn = run_ps("processes_named", names="python")
    cpu_named = pn.get("cpu_percent") or 0
    check(cpu_named >= per * n * 0.5, "processes_named: app cpu", f"python total {cpu_named}%  (expected ≥ {per * n * 0.5:.0f}%)")
    for p in procs:
        p.terminate()

    # ---- memory and disk against psutil
    m = run_ps("metrics")
    vm = psutil.virtual_memory()
    check(abs(m["memory"]["percent"] - vm.percent) <= 3, "metrics: memory %", f"remote {m['memory']['percent']}%  psutil {vm.percent}%")
    sysd = os.environ.get("SystemDrive", "C:") + "\\"
    du = psutil.disk_usage(sysd)
    check(abs(m["system_disk"]["percent_used"] - du.percent) <= 0.5, "metrics: system disk %",
          f"remote {m['system_disk']['percent_used']}%  psutil {du.percent}%")
    up = (time.time() - psutil.boot_time()) / 3600
    check(abs(m["uptime_hours"] - up) <= 0.2, "metrics: uptime", f"remote {m['uptime_hours']} h  psutil {up:.1f} h")
    check(abs(m["processes"] - len(psutil.pids())) <= 15, "metrics: process count",
          f"remote {m['processes']}  psutil {len(psutil.pids())}")

    # ---- network throughput during a download
    done = threading.Event()

    def download():
        # public speed-test file, 50 MB at a time (larger requests stall): keeps the link busy until done
        while not done.is_set():
            try:
                with httpx.stream("GET", "https://speed.cloudflare.com/__down?bytes=50000000", timeout=30) as r:
                    for _ in r.iter_bytes(1 << 16):
                        if done.is_set():
                            break
            except Exception:  # noqa: BLE001
                time.sleep(1)
    t = threading.Thread(target=download, daemon=True)
    t.start()
    time.sleep(3)
    a = psutil.net_io_counters()
    t0 = time.time()
    net = run_ps("network_info")
    b = psutil.net_io_counters()
    local_rx = (b.bytes_recv - a.bytes_recv) * 8 / 1000 / (time.time() - t0)
    done.set()
    rx = net["throughput"]["rx_kbps"]
    if local_rx < 2000:
        print(f"SKIP  network_info: rx throughput        no real traffic during the test ({local_rx:.0f} kb/s); "
              "check the internet connection and run again")
    else:
        check(0.3 <= rx / local_rx <= 3, "network_info: rx throughput",
              f"remote {rx} kb/s  psutil avg {local_rx:.0f} kb/s (during a download)")

    print(f"\n{sum(ok for ok, _ in results)}/{len(results)} passed")


if __name__ == "__main__":
    mp.freeze_support()
    main()
