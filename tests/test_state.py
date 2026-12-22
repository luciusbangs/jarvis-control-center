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
    # Independent boundary, child generation, and diagnostic overlay test.
    def genid(): return str(uuid.uuid4())
    def send(lane,g,op,**kw): return s.apply(dict(event=genid(),revision=s.STATE["revision"],lane=lane,generation=g,op=op,**kw))
    def rejected(fn):
        try: fn()
        except (s.Conflict, ValueError): return
        raise AssertionError("invalid event accepted")
    assert len(s.MAIN)==25 and len(s.CHILD)==125
    p,c=genid(),genid()
    send("W25",p,"reserve",title="Boundary",total=1)
    rejected(lambda:send("W25S5",c,"reserve",title="Child",total=1,parent_generation=genid()))
    send("W25S5",c,"reserve",title="Child",total=1,parent_generation=p)
    send("W25",p,"start")
    def child(op,**kw): return send("W25S5",c,op,parent_generation=p,**kw)
    child("start")
    k=genid()
    v=child("trouble_hold",case=k)
    assert v["rows"]["W25S5"]["display"]=="Troubleshooting" and v["role_active"]["FRIDAY"]
    assert v["rows"]["W25"]["display"]=="Working"
    rejected(lambda: child("trouble_resolve",case=genid()))
    v=child("trouble_resolve",case=k)
    assert v["rows"]["W25S5"]["display"]=="Working" and not any(c["participant"]=="W25S5" for c in v["phase_review"]["cases"])
    assert v["role_active"]["FRIDAY"] == bool(v["phase_review"]["cases"])
    child("progress",verified=1);child("stop");child("finish")
    send("W25",p,"progress",verified=1);send("W25",p,"stop");send("W25",p,"finish")
    assert s.projection()["rows"]["W25"]["display"]=="Ready"
    q=genid();send("W25",q,"reserve",title="Reuse",total=1)
    rejected(lambda:child("start"))
    assert s.projection()["role_active"]["EDITH"]
    rejected(lambda: send("W26",genid(),"reserve",title="Invalid",total=1))
    f=genid();send("FRIDAY",f,"reserve",title="Review",total=1);send("FRIDAY",f,"start")
    assert s.projection()["role_active"]["FRIDAY"]
    rejected(lambda:send("FRIDAY",f,"trouble_hold",case=genid()))
    for i in range(1,7):
        pp=genid();send(f"W{i+1}",pp,"reserve",title="Parent",total=1)
        send(f"W{i+1}S1",genid(),"reserve",title="Child",total=1,parent_generation=pp)
    rejected(lambda:send("W25S1",genid(),"reserve",title="Seventh",total=1,parent_generation=q))
    k=genid();send("W25",q,"trouble_start",case=k)
    s.STATE["rows"]["W25"]["trouble"]["until"]=0
    assert s.projection()["rows"]["W25"]["display"]=="Scoping"
    print("PASS: 25 parents, 125 child identifiers, 6 live child slots, W25S5 exact binding, stale parent refusal, hold/resolve, expiry and assistant OR triggers.")
