from fastapi import BackgroundTasks, FastAPI,HTTPException, Query,File, UploadFile
from typing import Literal
from app.schemas import JobCreate,JobResponse, JobUpdate
from app.database import engine, SessionLocal
from uuid import uuid4
from app import models
import shutil
from pathlib import Path

from app.worker import run_job

UPLOAD_DIRECTORY = Path("uploads")

UPLOAD_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True
)

models.Base.metadata.create_all(bind=engine)
app = FastAPI()



@app.get("/")
def home():
    return {"message": "Document Platform API"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/jobs", response_model=JobResponse, status_code=201)
def create_job(job: JobCreate):
    db = SessionLocal()
    try:
        job_id = str(uuid4())
        created_job = models.Job(
            id=job_id,
            filename=job.filename,
            operation=job.operation,
            status="Pending"
        )

        db.add(created_job)
        db.commit()
        return created_job
    finally:
        db.close()


@app.get("/jobs", response_model=list[JobResponse])
def get_jobs(
    status: str | None = None,
    operation: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    sort_by: Literal["created_at", "status", "filename"] = "created_at",
    order: Literal["asc", "desc"] = "desc"
):
    db = SessionLocal()

    try:
        query = db.query(models.Job)

        if status is not None:
            query = query.filter(models.Job.status == status)

        if operation is not None:
            query = query.filter(models.Job.operation == operation)

        sort_column = getattr(models.Job, sort_by)

        if order == "asc":
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())

        jobs = query.offset(skip).limit(limit).all()

        return jobs

    finally:
        db.close()

@app.get("/jobs/{job_id}")
def get_job(job_id: str):

    db = SessionLocal()
    try:
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return job
    finally:
        db.close()


@app.delete("/jobs/{job_id}")
def delete_job(job_id: str):
    db = SessionLocal()
    try:
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        deleted_job = {
            "id": job.id,
            "filename": job.filename,
            "operation": job.operation,
            "status": job.status
        }
        db.delete(job)
        db.commit()
        return {"message": "Job deleted successfully", "job": deleted_job}
    finally:
        db.close()

@app.put("/jobs/{job_id}", response_model=JobResponse)
def update_job(job_id: str, update: JobUpdate):
    db = SessionLocal()

    try:
        job = (
            db.query(models.Job)
            .filter(models.Job.id == job_id)
            .first()
        )

        if job is None:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )

        job.status = update.status

        db.commit()

        return job
    finally:
        db.close()        


@app.post(
    "/upload",
    response_model=JobResponse,
    status_code=201
)
def upload_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    db = SessionLocal()

    try:
        if file.filename is None:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file has no filename"
            )

        file_extension = Path(file.filename).suffix.lower()

        if file_extension not in [".pdf", ".pptx"]:
            raise HTTPException(
                status_code=400,
                detail="Only PDF and PPTX files are allowed"
            )

        job_id = str(uuid4())

        saved_filename = f"{job_id}{file_extension}"
        file_path = UPLOAD_DIRECTORY / saved_filename

        with file_path.open("wb") as destination:
            shutil.copyfileobj(file.file, destination)

        created_job = models.Job(
            id=job_id,
            filename=file.filename,
            operation="explain",
            status="Pending"
        )

        db.add(created_job)
        db.commit()
        background_tasks.add_task(run_job, job_id)
        return created_job

    finally:
        file.file.close()
        db.close()