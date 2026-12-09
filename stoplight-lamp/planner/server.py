#!/usr/bin/env python3
"""Local planner for the stoplight lamp: pick options in a browser page, see
the estimated filament, save them to options.toml and build.

  mise run planner            (or: python3 planner/server.py [--port N] [--no-open])

Serves planner/index.html on 127.0.0.1 only. The page calls:
  GET  /api/state   the defaults (read from models/lamp.py), options.toml's
                    overrides and the last build's weights (build/weights.json)
  POST /api/save    {"overrides": {...}}: validates and writes options.toml
  POST /api/build   runs `mise run build` and returns its output
Standard library only.
"""
import argparse
import json
import math
import re
import subprocess
import sys
import tomllib
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
LAMP = PROJECT / "models" / "lamp.py"
OPTIONS = PROJECT / "options.toml"
WEIGHTS = PROJECT / "build" / "weights.json"
PAGE = Path(__file__).resolve().parent / "index.html"
HEADER = """# Stoplight lamp options: overrides for the parameter defaults in
# models/lamp.py (any name there, and ROWS). `mise run planner` writes this
# file; you can also edit it by hand. Empty means the lamp as designed.
"""


def defaults():
    """Parameter defaults from the lists in models/lamp.py, and ROWS."""
    text = LAMP.read_text()
    out = {}
    for name, value in re.findall(r'^\s*\("(\w+)",\s*([^,]+),', text, re.M):
        try:
            out[name] = float(value)
        except ValueError:
            pass  # an expression, such as Pitch: the planner doesn't set it
    rows = re.search(r"^ROWS = \[([\d,\s]+)\]", text, re.M)
    return out, [int(n) for n in rows.group(1).split(",")] if rows else []


def overrides():
    return tomllib.loads(OPTIONS.read_text()) if OPTIONS.exists() else {}


def state():
    params, rows = defaults()
    weights = json.loads(WEIGHTS.read_text()) if WEIGHTS.exists() else None
    return {"defaults": params, "rows": rows, "overrides": overrides(), "weights": weights}


def validate(new):
    """Overrides from the page: known names with numbers, ROWS a list of small
    whole numbers. Values equal to the default are dropped."""
    params, rows = defaults()
    clean = {}
    for k, v in new.items():
        if k == "ROWS":
            if not (isinstance(v, list) and 1 <= len(v) <= 15
                    and all(isinstance(n, int) and 1 <= n <= 20 for n in v)):
                raise ValueError("ROWS must be a list of 1 to 15 whole numbers from 1 to 20")
            if v != rows:
                clean[k] = v
        elif k in params:
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                raise ValueError(f"{k} must be a number")
            if abs(v - params[k]) > 1e-9:
                clean[k] = v
        else:
            raise ValueError(f"unknown parameter {k}")
    return clean


def write_options(clean):
    lines = [HEADER]
    for k, v in clean.items():
        lines.append(f"{k} = [{', '.join(map(str, v))}]" if k == "ROWS" else f"{k} = {v:g}")
    OPTIONS.write_text("\n".join(lines).rstrip() + "\n")


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/state":
            self.send(200, state())
        else:
            self.send(404, {"error": "not found"})

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/save":
                write_options(validate(body.get("overrides", {})))
                self.send(200, state())
            elif self.path == "/api/build":
                run = subprocess.run(["mise", "run", "build"], cwd=PROJECT, capture_output=True,
                                     text=True, timeout=1800)
                out = (run.stdout + run.stderr).strip().splitlines()
                self.send(200, {"ok": run.returncode == 0, "output": "\n".join(out[-60:]), "state": state()})
            else:
                self.send(404, {"error": "not found"})
        except (ValueError, json.JSONDecodeError, tomllib.TOMLDecodeError) as e:
            self.send(400, {"error": str(e)})
        except subprocess.TimeoutExpired:
            self.send(504, {"error": "the build took over 30 minutes"})

    def log_message(self, fmt, *args):
        pass  # quiet: the page shows what happened


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true", help="don't open a browser")
    args = ap.parse_args()
    for port in range(args.port, args.port + 10):
        try:
            httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        sys.exit(f"planner: no free port from {args.port}")
    url = f"http://127.0.0.1:{port}/"
    print(f"Stoplight lamp planner at {url} (Ctrl-C to stop)")
    if not args.no_open:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
