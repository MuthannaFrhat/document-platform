from fastapi import FastAPI,HTTPException
from app.schemas import JobCreate,JobResponse
from uuid import uuid4

app = FastAPI()
jobs = {}


@app.get("/")
def home():
    return {"message": "Document Platform API"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/jobs", response_model=JobResponse, status_code=201)
def create_job(job: JobCreate):
    job_id = str(uuid4())
    created_job = {
        "id": job_id,
        "filename": job.filename,
        "operation": job.operation,
        "status": "Pending"
    }

    jobs[job_id] = created_job
    return created_job


@app.get("/jobs")
def get_jobs():
    return jobs

@app.get("/jobs/{job_id}")
def get_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]


@app.delete("/jobs/{job_id}")
def delete_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    deleted_job = jobs.pop(job_id)
    return {"message": "Job deleted successfully", "job": deleted_job}