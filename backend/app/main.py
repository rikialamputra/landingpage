import os, hmac
from fastapi import FastAPI, Depends, HTTPException, Header
from pydantic import BaseModel, Field
from .db import init_db, add_job, get_job, list_jobs, list_audit

app=FastAPI(title="AlamHost Provisioning API",version="0.1.0",docs_url=None,redoc_url=None)
@app.on_event("startup")
def startup(): init_db()

def auth(authorization: str | None = Header(default=None)):
    expected=os.getenv("API_TOKEN","")
    if not expected or len(expected)<32:
        raise HTTPException(503,"API token is not configured securely")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401,"Bearer token required")
    supplied=authorization[7:]
    if not hmac.compare_digest(supplied,expected):
        raise HTTPException(401,"Invalid token")

class JobCreate(BaseModel):
    kind: str = Field(pattern="^(docker|apache|nat)$")
    payload: dict = Field(default_factory=dict)

@app.get("/health")
def health(): return {"status":"ok","service":"alamhost-provisioning-backend","phase":"foundation"}

@app.post("/api/v1/jobs",dependencies=[Depends(auth)],status_code=202)
def create_job(body: JobCreate):
    # Jobs are recorded only; execution intentionally disabled in this phase.
    jid=add_job(body.kind,body.payload)
    return {"job_id":jid,"status":"queued","execution_enabled":False}

@app.get("/api/v1/jobs",dependencies=[Depends(auth)])
def jobs(limit:int=50):
    if limit<1 or limit>100: raise HTTPException(400,"limit must be 1..100")
    return {"jobs":list_jobs(limit)}

@app.get("/api/v1/jobs/{job_id}",dependencies=[Depends(auth)])
def job(job_id:str):
    found=get_job(job_id)
    if not found: raise HTTPException(404,"Job not found")
    return found

@app.get("/api/v1/audit",dependencies=[Depends(auth)])
def audit(limit:int=100):
    if limit<1 or limit>200: raise HTTPException(400,"limit must be 1..200")
    return {"records":list_audit(limit)}
