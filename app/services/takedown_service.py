from sqlalchemy.orm import Session
from app.db import crud, models
from fastapi import HTTPException

class TakedownService:
    @staticmethod
    def issue_takedown(db: Session, finding_id: int):
        # 1. Verify scan finding exists
        scan_finding = db.query(models.ScanFinding).filter(models.ScanFinding.id == finding_id).first()
        if not scan_finding:
            raise HTTPException(status_code=404, detail="Scan finding not found.")
            
        # 2. Create Takedown record
        return crud.create_takedown(db, finding_id)

    @staticmethod
    def list_takedowns(db: Session):
        return db.query(models.Takedown).all()
