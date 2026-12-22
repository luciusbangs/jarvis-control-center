from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import json, os, time, hmac, uuid, threading
from pathlib import Path

TOKEN = os.environ.get("JARVIS_TOKEN", "")
if len(TOKEN) < 32:
    raise SystemExit("Set a private JARVIS_TOKEN of at least 32 characters")
FILE = Path("state.json")
LOCK = threading.Lock()
LANES = {"JARVIS"} | {f"W{i}" for i in range(1, 6)}
STATE = json.loads(FILE.read_text()) if FILE.exists() else {
    "revision": 0, "rows": {}, "events": []}
for row in STATE["rows"].values():
    row["lease"] = 0  # Restart is not evidence of ongoing execution.

class Conflict(ValueError):
    pass

def projection():
    out = json.loads(json.dumps(STATE))
    for row in out["rows"].values():
        if row["phase"] in ("work", "checking"):
            row["display"] = (
                "Working" if row["phase"] == "work" else "Checking"
            ) if row["lease"] > time.time() else "Unverified"
        elif row["phase"] == "done":
            row["display"] = "Ready"
        else:
            row["display"] = "Scoping"
    return out

def apply(e):
    global STATE
    allowed = {"event", "revision", "lane", "generation", "op",
               "title", "total", "verified"}
    if not isinstance(e, dict) or set(e) - allowed:
        raise ValueError("fields")
    lane, gen, eid, op = (e[k] for k in ("lane", "generation", "event", "op"))
    if lane not in LANES or str(uuid.UUID(gen)) != gen or str(uuid.UUID(eid)) != eid:
        raise ValueError("IDs")
    prior = next((x for x in STATE["events"] if x["event"] == eid), None)
    if prior:
        if prior["request"] != e:
            raise Conflict("event collision")
        return projection()
    if type(e.get("revision")) != int or e["revision"] != STATE["revision"]:
        raise Conflict("reread revision")
    draft = json.loads(json.dumps(STATE))
    r = draft["rows"].get(lane)
    now = time.time()
    if op == "reserve":
        if r and r["phase"] != "done":
            raise Conflict("lane occupied")
        if any(x["request"]["generation"] == gen for x in draft["events"]):
            raise Conflict("generation already used")
        title, total = e.get("title"), e.get("total")
        if not isinstance(title, str) or not 1 <= len(title.strip()) <= 100:
            raise ValueError("safe title required")
        if type(total) != int or not 1 <= total <= 1000:
            raise ValueError("total")
        r = {"generation": gen, "title": title, "phase": "scope",
             "verified": 0, "total": total, "lease": 0, "stopped": False}
        draft["rows"][lane] = r
    else:
        if not r or r["generation"] != gen or r["phase"] == "done":
            raise Conflict("changed generation")
        if op == "start" and r["phase"] == "scope":
            r.update(phase="work", lease=now+45)
        elif op == "renew" and r["phase"] in ("work", "checking") and not r["stopped"] and r["lease"] > now:
            r["lease"] = now+45
        elif op == "progress" and not r["stopped"] and r["lease"] > now:
            n = e.get("verified")
            if type(n) != int or not r["verified"] <= n <= r["total"]:
                raise ValueError("verified count")
            r["verified"] = n
        elif op == "check" and r["phase"] == "work" and r["lease"] > now:
            r["phase"] = "checking"
        elif op == "stop" and r["phase"] in ("work", "checking"):
            r.update(lease=0, stopped=True)
        elif op == "finish" and r["stopped"] and r["verified"] == r["total"]:
            r["phase"] = "done"
        else:
            raise Conflict("invalid lifecycle or expired proof")
    draft["revision"] += 1
    draft["events"].append({"event": eid, "request": e, "at": now})
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(draft, indent=2))
    os.replace(tmp, FILE)
    STATE = draft
    return projection()

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, value, is_html=False):
        body = value.encode() if is_html else json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8" if is_html else "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path == "/":
            self.reply(200, Path("index.html").read_text(), True)
        elif self.path == "/state":
            with LOCK:
                self.reply(200, projection())
        else:
            self.reply(404, {"error": "route"})
    def do_POST(self):
        if self.path != "/event":
            return self.reply(404, {"error": "route"})
        if not hmac.compare_digest(self.headers.get("Authorization", ""), "Bearer " + TOKEN):
            return self.reply(403, {"error": "authorization"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 4096:
                raise ValueError("size")
            e = json.loads(self.rfile.read(n))
            with LOCK:
                out = apply(e)
            self.reply(200, out)
        except Conflict as ex:
            self.reply(409, {"error": str(ex)})
        except (ValueError, KeyError, TypeError):
            self.reply(400, {"error": "invalid event"})

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
