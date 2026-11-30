import os, sqlite3, json, uuid
from datetime import datetime, timezone

DB_PATH = os.getenv("DATABASE_PATH", "/data/alamhost.db")

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def connect():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS jobs (
          id TEXT PRIMARY KEY, kind TEXT NOT NULL, status TEXT NOT NULL,
          payload TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
          result TEXT, error TEXT
        );
        CREATE TABLE IF NOT EXISTS audit (
          id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL,
          job_id TEXT, detail TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_jobs_created ON jobs(created_at DESC);
        CREATE INDEX IF NOT EXISTS idx_audit_created ON audit(created_at DESC);
        """)
def add_job(kind, payload):
    now=utc_now(); jid=str(uuid.uuid4())
    with connect() as db:
        db.execute("INSERT INTO jobs(id,kind,status,payload,created_at,updated_at) VALUES(?,?,?,?,?,?)",
                   (jid,kind,"queued",json.dumps(payload),now,now))
        db.execute("INSERT INTO audit(action,job_id,detail,created_at) VALUES(?,?,?,?)",
                   ("job.created",jid,json.dumps({"kind":kind}),now))
    return jid
def get_job(jid):
    with connect() as db:
        row=db.execute("SELECT * FROM jobs WHERE id=?",(jid,)).fetchone()
    if not row: return None
    out=dict(row); out["payload"]=json.loads(out["payload"])
    if out["result"]: out["result"]=json.loads(out["result"])
    return out
def list_jobs(limit=50):
    with connect() as db:
        rows=db.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
    result=[]
    for row in rows:
        out=dict(row); out["payload"]=json.loads(out["payload"])
        if out["result"]: out["result"]=json.loads(out["result"])
        result.append(out)
    return result
def list_audit(limit=100):
    with connect() as db:
        rows=db.execute("SELECT * FROM audit ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
    return [dict(r) for r in rows]
