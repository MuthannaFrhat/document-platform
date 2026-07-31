
from pathlib import Path
from app.database import SessionLocal
from app import models
from app.gemini_explainer import read_file

def run_job(job_id: str):
    # Fetch a job with the specified ID
    db = SessionLocal()
    try:
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        if job is None:
            return
        job.status = "Processing"
        db.commit()
        extension = Path(job.filename).suffix.lower()
        file_path = Path("uploads") / f"{job.id}{extension}"
        extract_text = read_file(file_path)
        print(extract_text)
        job.status = "Completed"
        db.commit()
    finally:
        db.close()
        
         