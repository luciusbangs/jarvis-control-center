from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import json, os, time, hmac, uuid, threading
from pathlib import Path

TOKEN = os.environ.get("JARVIS_TOKEN", "")
if len(TOKEN) < 32:
    raise SystemExit("Set a private JARVIS_TOKEN of at least 32 characters")
FILE = Path("state.json")
LOCK = threading.Lock()
ROLES = {"JARVIS", "EDITH", "FRIDAY", "ULTRON"}
MAIN = {f"W{i}" for i in range(1, 26)}
CHILD = {f"W{i}S{j}": f"W{i}" for i in range(1, 26) for j in range(1, 6)}
LANES = ROLES | MAIN | set(CHILD)
CHILD_LIMIT = 6
STATE = json.loads(FILE.read_text()) if FILE.exists() else {
    "revision": 0, "rows": {}, "events": []}
for row in STATE["rows"].values():
    row["lease"] = 0  # Restart is not evidence of ongoing execution.
    row.setdefault("phase_since", time.time()) # Existing state without an anchor starts observed age now.

REVIEW_PULSE = {"checked_at": None, "cases": []}

class Conflict(ValueError):
    pass

def case_current(row, now):
    c = row.get("trouble")
    return bool(c and row["phase"] != "done" and (c["held"] or c["until"] > now))

def review_cases(rows, now):
    """Diagnose overdue evidence, never change a task or grant a work lease."""
    findings = []
    for lane, row in rows.items():
        if lane == "FRIDAY" or row["phase"] == "done":
            continue
        since = row.get("phase_since", now)
        age = max(0, now-since)
        reason = None
        if row["phase"] == "scope" and age >= 60:
            reason = "scope_overdue"
        elif row["phase"] in ("work", "checking") and not row["stopped"] and row["lease"] <= now:
            reason = "work_proof_expired"
        elif row["phase"] == "checking" and age >= 300 and row["lease"] <= now:
            reason = "verification_overdue"
        if reason:
            case = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{lane}:{row['generation']}:{row['phase']}:{since}"))
            findings.append({"case_id":case,"participant":lane,"phase":row["phase"],"age_seconds":round(age,2),
                             "reason":reason,"assigned_to":"FRIDAY"})
    return findings

def watchdog_pulse():
    global REVIEW_PULSE
    now = time.time()
    REVIEW_PULSE = {"checked_at":now,"cases":review_cases(STATE["rows"],now)}

def watchdog_loop():
    while True:
        with LOCK:
            watchdog_pulse()
        time.sleep(2)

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
        if case_current(row, time.time()):
            row["display"] = "Troubleshooting"
    now = time.time()
    out["phase_review"] = {"checked_at":REVIEW_PULSE["checked_at"],"cases":review_cases(out["rows"],now)}
    for row in out["rows"].values():
        row["phase_age_seconds"] = max(0, now - row.get("phase_since",now))
    out["role_active"] = {
        "EDITH": out["rows"].get("EDITH", {}).get("display") in ("Working", "Checking") or any(r["display"] == "Scoping" for r in out["rows"].values()),
        "FRIDAY": out["rows"].get("FRIDAY", {}).get("display") in ("Working", "Checking") or any(r["display"] == "Troubleshooting" for r in out["rows"].values()) or bool(out["phase_review"]["cases"])
    }
    return out

def apply(e):
    global STATE
    allowed = {"event", "revision", "lane", "generation", "op",
               "title", "total", "verified", "parent_generation", "case"}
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
    if lane in CHILD:
        parent = draft["rows"].get(CHILD[lane])
        if not parent or parent["phase"] == "done" or parent["generation"] != e.get("parent_generation"):
            raise Conflict("parent generation")
        if r and op != "reserve" and r.get("parent_generation") != parent["generation"]:
            raise Conflict("child parent changed")
    elif "parent_generation" in e:
        raise ValueError("not a child")
    prior_phase = r.get("phase") if r else None
    if op == "reserve":
        if lane in CHILD and sum(x in CHILD and y["phase"] != "done" for x,y in draft["rows"].items()) >= CHILD_LIMIT:
            raise Conflict("child verification slots occupied")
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
             "verified": 0, "total": total, "lease": 0, "stopped": False, "phase_since":now}
        if lane in CHILD:
            r["parent_generation"] = e["parent_generation"]
        draft["rows"][lane] = r
    else:
        if not r or r["generation"] != gen or r["phase"] == "done":
            raise Conflict("changed generation")
        if op in ("trouble_hold", "trouble_start", "trouble_renew", "trouble_resolve"):
            if lane == "FRIDAY" or str(uuid.UUID(e["case"])) != e["case"]:
                raise ValueError("case target")
            c = r.get("trouble")
            if op in ("trouble_hold", "trouble_start"):
                if case_current(r, now) or any(x["request"].get("case") == e["case"] for x in draft["events"]):
                    raise Conflict("case exists or reused")
                r["trouble"] = {"id": e["case"], "held": op == "trouble_hold", "until": now+60}
            elif not c or c["id"] != e["case"]:
                raise Conflict("case changed")
            elif op == "trouble_resolve":
                r.pop("trouble")
            elif not c["held"] and c["until"] > now:
                c["until"] = now+60
            else:
                raise Conflict("case renewal invalid")
        elif op == "start" and r["phase"] == "scope":
            r.update(phase="work", lease=now+45)
        elif op == "renew" and r["phase"] in ("work", "checking") and not r["stopped"] and r["lease"] > now:
            r["lease"] = now+45
        elif op == "resume" and r["phase"] in ("work", "checking") and not r["stopped"] and r["lease"] <= now:
            # The authenticated caller must have a fresh actual observation; not a timer guess.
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
            if case_current(r, now) or any(x in CHILD and CHILD[x] == lane and y.get("parent_generation") == gen and y["phase"] != "done" for x,y in draft["rows"].items()):
                raise Conflict("unresolved case or child")
            r["phase"] = "done"
            r.pop("trouble", None)
        else:
            raise Conflict("invalid lifecycle or expired proof")
    if r["phase"] != prior_phase: r["phase_since"] = now
    draft["revision"] += 1
    draft["events"].append({"event": eid, "request": e, "at": now})
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(draft, indent=2))
    os.replace(tmp, FILE)
    STATE = draft
    watchdog_pulse()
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
    threading.Thread(target=watchdog_loop, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
