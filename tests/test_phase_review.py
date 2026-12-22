import importlib.util,tempfile,uuid,os,time
from pathlib import Path
here=Path(__file__).resolve().parent.parent
os.environ["JARVIS_TOKEN"]="test-only-"+ "x"*40
with tempfile.TemporaryDirectory() as tmp:
 os.chdir(tmp)
 spec=importlib.util.spec_from_file_location("server",here/"local/server.py")
 s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
 gid=lambda:str(uuid.uuid4())
 p,c=gid(),gid()
 def call(lane,gen,op,**extra):
  return s.apply(dict(event=gid(),revision=s.STATE["revision"],lane=lane,generation=gen,op=op,**extra))
 call("W1",p,"reserve",title="Parent",total=1)
 call("W1S1",c,"reserve",parent_generation=p,title="Child",total=1)
 t=time.time()
 parent=s.STATE["rows"]["W1"];parent["phase_since"]=t-65
 first=s.projection()["phase_review"]["cases"][0]
 assert first["reason"]=="scope_overdue" and first["assigned_to"]=="FRIDAY"
 call("W2",gid(),"reserve",title="Other",total=1)
 assert s.projection()["phase_review"]["cases"][0]["case_id"]==first["case_id"]
 call("W1",p,"start");assert not any(c["participant"]=="W1" for c in s.projection()["phase_review"]["cases"])
 call("W1S1",c,"start",parent_generation=p)
 s.STATE["rows"]["W1S1"]["lease"]=time.time()-1
 assert any(q["participant"]=="W1S1" and q["reason"]=="work_proof_expired" for q in s.projection()["phase_review"]["cases"])
 call("W1S1",c,"resume",parent_generation=p)
 assert not any(q["participant"]=="W1S1" for q in s.projection()["phase_review"]["cases"])
 call("W1S1",c,"progress",parent_generation=p,verified=1)
 call("W1S1",c,"stop",parent_generation=p)
 try:call("W1S1",c,"resume",parent_generation=p)
 except s.Conflict:pass
 else:raise AssertionError("stopped child resurrected")
 s.STATE["rows"]["W1S1"]["phase_since"]=time.time()-700
 call("W1S1",c,"finish",parent_generation=p)
 assert s.projection()["rows"]["W1S1"]["display"]=="Ready"
 print("PASS phase age across other writes, deduplication, fresh-proof review, expired lease recovery, no resurrection, delayed child closeout")
