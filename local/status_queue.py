"""Reference SQLite queue, not the hosted WordPress implementation.
Caller authenticates and supplies real observations; receipt producer is separate."""
import sqlite3, json, uuid
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS binding (participant TEXT PRIMARY KEY, generation TEXT, parent TEXT);
CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, payload TEXT NOT NULL, claim TEXT, deadline REAL, state TEXT DEFAULT 'pending');
CREATE TABLE IF NOT EXISTS native (participant TEXT PRIMARY KEY, generation TEXT, parent TEXT, epoch TEXT, observed REAL, expires REAL, active INTEGER);
"""

@contextmanager
def tx(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.commit()
    except Exception:
        db.rollback()
        raise

def initialize(db):
    db.executescript(SCHEMA)

def bind(db, participant, generation, parent=None):
    with tx(db):
        db.execute("INSERT OR REPLACE INTO binding VALUES (?,?,?)",(participant,generation,parent))

def enqueue(db, e):
    keys={'id','participant','generation','parent','epoch','op','observed'}
    if set(e)!=keys or e['op'] not in ('start','renew','stop') or not isinstance(e['observed'],(int,float)):
        raise ValueError('invalid event')
    payload=json.dumps(e,sort_keys=True,separators=(',',':'))
    with tx(db):
        old=db.execute("SELECT payload,state FROM events WHERE id=?",(e['id'],)).fetchone()
        if old:
            if old[0]!=payload: raise ValueError("event collision")
            return old[1]
        if db.execute("SELECT generation,parent FROM binding WHERE participant=?",(e['participant'],)).fetchone()!=(e['generation'],e['parent']):
            raise ValueError("binding mismatch")
        db.execute("INSERT INTO events(id,payload) VALUES (?,?)",(e['id'],payload))
        return 'pending'

def claim(db, now, ttl=5):
    with tx(db):
        row=db.execute("SELECT id FROM events WHERE state='pending' OR (state='claimed' AND deadline<=?) ORDER BY rowid LIMIT 1",(now,)).fetchone()
        if not row:return None
        tag=str(uuid.uuid4())
        db.execute("UPDATE events SET claim=?,deadline=?,state='claimed' WHERE id=?",(tag,now+ttl,row[0]))
        return row[0],tag

def apply(db, eid, tag, now, lease=45):
    """Run only after a separately authenticated pulse; now is trusted consumer time."""
    with tx(db):
        row=db.execute("SELECT payload,claim,deadline,state FROM events WHERE id=?",(eid,)).fetchone()
        if not row or row[3]!='claimed' or row[1]!=tag or row[2]<=now:return 'stale-claim'
        e=json.loads(row[0]); p,g,par,ep,o,op=(e[k] for k in ('participant','generation','parent','epoch','observed','op'))
        binding=db.execute("SELECT generation,parent FROM binding WHERE participant=?",(p,)).fetchone()
        prev=db.execute("SELECT generation,parent,epoch,observed,expires,active FROM native WHERE participant=?",(p,)).fetchone()
        same=prev and prev[:3]==(g,par,ep)
        valid=binding==(g,par) and now-lease<o<=now and (not prev or prev[:2]!=(g,par) or o>prev[3])
        if op=='start':
            valid=valid and (not prev or prev[:2]!=(g,par) or (not same and (not prev[5] or prev[4]<=now)))
        elif op=='renew':
            valid=valid and same and prev[5] and prev[4]>now
        else:
            valid=valid and same
        state='applied' if valid else 'rejected'
        if valid:
            db.execute("INSERT OR REPLACE INTO native VALUES (?,?,?,?,?,?,?)",(p,g,par,ep,o,o+(lease if op!='stop' else 0),int(op!='stop')))
        db.execute("UPDATE events SET state=? WHERE id=? AND claim=?",(state,eid,tag))
        return state
