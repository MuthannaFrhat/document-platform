
from pathlib import Path
from app.database import SessionLocal
from app import models
from app.gemini_explainer import generate_summary, read_file

def run_job(job_id: str):
    db = SessionLocal()

    try:
        job = db.query(models.Job).filter(models.Job.id == job_id).first()

        if job is None:
            return

        job.status = "Processing"
        db.commit()

        extension = Path(job.filename).suffix.lower()
        file_path = Path("uploads") / f"{job.id}{extension}"

        extracted_text = read_file(file_path)
        job.summary = generate_summary(extracted_text)
        job.status = "Completed"
        db.commit()

    except Exception as error:
        db.rollback()

        job = db.query(models.Job).filter(models.Job.id == job_id).first()

        if job:
            job.status = "Failed"
            db.commit()

        print(f"Job {job_id} failed: {error}")

    finally:
        db.close()