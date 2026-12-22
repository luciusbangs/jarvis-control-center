import sqlite3,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'local'))
from status_queue import initialize,bind,enqueue,claim,apply
db=sqlite3.connect(':memory:',isolation_level=None)
initialize(db);bind(db,'JARVIS','a')
def event(id,op,t,epoch='e',gen='a'):
    return dict(id=id,participant='JARVIS',generation=gen,parent=None,epoch=epoch,op=op,observed=t)
e=event('1','start',100)
assert enqueue(db,e)=='pending'
a=claim(db,100,2);assert claim(db,101)==None
b=claim(db,103);assert a!=b
assert apply(db,*a,103)=='stale-claim'
assert apply(db,*b,103)=='applied'
assert enqueue(db,e)=='applied'
assert apply(db,*b,104)=='stale-claim'
assert claim(db,104)==None
enqueue(db,event('2','renew',110));assert apply(db,*claim(db,110),110)=='applied'
enqueue(db,event('3','stop',111));assert apply(db,*claim(db,111),111)=='applied'
assert db.execute('SELECT active FROM native').fetchone()==(0,)
enqueue(db,event('4','start',112,epoch='new'));assert apply(db,*claim(db,112),112)=='applied'
enqueue(db,event('5','renew',115,epoch='new'));assert apply(db,*claim(db,160),160)=='rejected'
bind(db,'JARVIS','b')
try:enqueue(db,event('6','stop',161,epoch='new'))
except ValueError:pass
else:raise AssertionError('old binding accepted')
print('PASS: claim exclusion, safe reclaim, stale claim, idempotency, start, renew, stop, fresh epoch, expiry, old binding rejection')
