import os
import tempfile
from fastapi.testclient import TestClient

TOKEN = "a" * 64
tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
tmp.close()
os.environ["API_TOKEN"] = TOKEN
os.environ["DATABASE_PATH"] = tmp.name

from app.main import app

def setup_client():
    return TestClient(app)

def test_health():
    with setup_client() as c:
        r=c.get("/health")
        assert r.status_code==200
        assert r.json()["status"]=="ok"

def test_auth_required_and_rejects_wrong_token():
    with setup_client() as c:
        assert c.get("/api/v1/jobs").status_code==401
        assert c.get("/api/v1/jobs",headers={"Authorization":"Bearer "+"b"*64}).status_code==401

def test_create_job_then_read_and_audit():
    with setup_client() as c:
        headers={"Authorization":"Bearer "+TOKEN}
        r=c.post("/api/v1/jobs",headers=headers,json={"kind":"docker","payload":{"customer":"test"}})
        assert r.status_code==202
        body=r.json()
        assert body["execution_enabled"] is False
        assert body["status"]=="queued"
        assert c.get("/api/v1/jobs/"+body["job_id"],headers=headers).status_code==200
        assert len(c.get("/api/v1/jobs",headers=headers).json()["jobs"])>=1
        assert len(c.get("/api/v1/audit",headers=headers).json()["records"])>=1

def test_invalid_job_kind_and_limits():
    with setup_client() as c:
        headers={"Authorization":"Bearer "+TOKEN}
        assert c.post("/api/v1/jobs",headers=headers,json={"kind":"shell"}).status_code==422
        assert c.get("/api/v1/jobs?limit=101",headers=headers).status_code==400
        assert c.get("/api/v1/audit?limit=201",headers=headers).status_code==400

def test_missing_job():
    with setup_client() as c:
        assert c.get("/api/v1/jobs/nonexistent",headers={"Authorization":"Bearer "+TOKEN}).status_code==404
