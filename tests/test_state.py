import importlib.util, tempfile, uuid, os, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent.parent
os.environ["JARVIS_TOKEN"]="test-only-"+ "x"*40
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    spec=importlib.util.spec_from_file_location("local_server",HERE/"local/server.py")
    s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
    gen=str(uuid.uuid4())
    def event(op, **extra):
        return dict(event=str(uuid.uuid4()),revision=s.STATE["revision"],lane="W1",generation=gen,op=op,**extra)
    def call(op, **extra): return s.apply(event(op, **extra))
    e=event("reserve",title="Test",total=2)
    assert s.apply(e)["rows"]["W1"]["display"]=="Scoping"
    assert s.apply(e)["revision"]==1
    assert call("start")["rows"]["W1"]["display"]=="Working"
    assert call("progress",verified=1)["rows"]["W1"]["verified"]==1
    assert call("check")["rows"]["W1"]["display"]=="Checking"
    assert call("progress",verified=2)["rows"]["W1"]["verified"]==2
    assert call("stop")["rows"]["W1"]["display"]=="Unverified"
    assert call("finish")["rows"]["W1"]["display"]=="Ready"
    old_rev=s.STATE["revision"]; old_gen=gen;gen=str(uuid.uuid4())
    assert call("reserve",title="Another",total=1)["rows"]["W1"]["display"]=="Scoping"
    for bad in [dict(event("start"),generation=old_gen),dict(event("start"),revision=old_rev)]:
        try:s.apply(bad)
        except s.Conflict:pass
        else:raise AssertionError("stale update accepted")
    call("start")
    s.STATE["rows"]["W1"]["lease"]=0
    assert s.projection()["rows"]["W1"]["display"]=="Unverified"
    print("PASS: reserve, idempotent retry, start, progress, checking, stop, finish, reuse, stale generation, stale revision, expiry.")
