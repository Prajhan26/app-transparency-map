#!/usr/bin/env python3
"""Tiny local review tool for data/seed_sheet.csv.

Run:  .venv/bin/python pipeline/seed_review/serve.py
Open: http://localhost:8765

Only fills final_type / final_answer. Saves after every label. Local only (127.0.0.1).
"""
import csv, json, os, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHEET = ROOT / "data" / "seed_sheet.csv"
PAGE = Path(__file__).with_name("index.html")
TYPES = ["location", "contacts", "sms", "call_logs", "installed_apps", "photos_files",
         "mic_camera", "notifications", "device_ids", "financial", "usage",
         "shared_partners", "kept_after_delete", "none"]
ANSWERS = ["YES", "NO", "NOT_MENTIONED", "UNCLEAR"]


def read():
    with SHEET.open(newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def write(fields, rows):
    fd, tmp = tempfile.mkstemp(dir=SHEET.parent, suffix=".csv")
    with os.fdopen(fd, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, SHEET)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == "/":
            return self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        if self.path == "/rows":
            _, rows = read()
            qfile = SHEET.parent / "review_queue.json"
            cfile = SHEET.parent / "claude_labels.csv"
            if qfile.exists():
                q = json.loads(qfile.read_text())
                why = {i: "Grok and Claude disagree" for i in q["disagree"]}
                why.update({i: "Random spot-check (they agreed)" for i in q["spot"]})
                rows = [dict(r, why=why[r["id"]]) for r in rows if r["id"] in why]
            if cfile.exists():
                with cfile.open(newline="") as f:
                    cl = {r["id"]: r for r in csv.DictReader(f)}
                for r in rows:
                    c = cl.get(r["id"], {})
                    r["claude_type"], r["claude_answer"] = c.get("claude_type", ""), c.get("claude_answer", "")
            return self.send(200, json.dumps({"rows": rows, "types": TYPES, "answers": ANSWERS}))
        self.send(404, "{}")

    def do_POST(self):
        if self.path != "/label":
            return self.send(404, "{}")
        if self.headers.get("Origin") not in (None, "http://localhost:8765", "http://127.0.0.1:8765"):
            return self.send(403, '{"error":"origin"}')
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        t, a = body.get("final_type", ""), body.get("final_answer", "")
        if t not in TYPES + [""] or a not in ANSWERS + [""]:
            return self.send(400, '{"error":"bad value"}')
        fields, rows = read()
        for r in rows:
            if r["id"] == body.get("id"):
                r["final_type"], r["final_answer"] = t, a
                write(fields, rows)
                return self.send(200, '{"ok":true}')
        self.send(404, '{"error":"no such id"}')


if __name__ == "__main__":
    print("Review tool: http://localhost:8765  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8765), H).serve_forever()
