
import time
from app.database import SessionLocal
from app import models

def run_job(job_id: str):
    # Fetch a job with the specified ID
    db = SessionLocal()
    try:
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        if job:
            job.status = "Processing"
            db.commit()
            time.sleep(10)  # Simulate job processing time
            job.status = "Completed"
            db.commit()
    finally:
        db.close()
        
         