import sys, os, uuid, json, urllib.request, hashlib
from pathlib import Path
BASE = "http://127.0.0.1:8765"
GEN = str(uuid.uuid4())
TOKEN = os.environ["JARVIS_TOKEN"]

def state():
    with urllib.request.urlopen(BASE + "/state", timeout=5) as r:
        return json.load(r)

def post(op, **extra):
    old = state()
    data = dict(event=str(uuid.uuid4()), revision=old["revision"], lane="W1",
                generation=GEN, op=op, **extra)
    req = urllib.request.Request(BASE + "/event", json.dumps(data).encode(),
        {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as r:
        ack = json.load(r)
    verify = state()
    assert verify["revision"] >= ack["revision"]
    assert verify["rows"]["W1"]["generation"] == GEN
    assert any(x["event"] == data["event"] for x in verify["events"])

p = Path(sys.argv[1])
started = False
post("reserve", title="Checksum Validation", total=3)
try:
    post("start")
    started = True
    assert p.is_file() and p.stat().st_size <= 10_000_000
    first = hashlib.sha256(p.read_bytes()).hexdigest()
    post("progress", verified=1)
    post("check")
    sha = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha.update(chunk)
    assert first == sha.hexdigest()
    post("progress", verified=2)
    assert len(first) == 64 and int(first, 16) >= 0
    post("progress", verified=3)
    post("stop")
    started = False
    post("finish")
    print(first)
except Exception:
    if started:
        try:
            post("stop")
        except Exception:
            pass
    raise
