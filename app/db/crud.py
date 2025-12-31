
from sqlalchemy.orm import Session
from app.db import models
from app.auth import security
from typing import Dict, Any, List
from datetime import datetime, timedelta

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: Any):
    hashed_password = security.get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def create_scan_entry(db: Session, user_id: int, original_url: str, findings: List[Dict[str, Any]]):
    # 1. Create ScanResult Summary
    db_scan_summary = models.ScanResult(
        user_id=user_id,
        original_video_url=original_url,
        found_copies_count=len(findings)
    )
    db.add(db_scan_summary)
    db.commit()
    db.refresh(db_scan_summary)

    # 2. Create detailed Findings
    for finding in findings:
        db_finding = models.ScanFinding(
            scan_result_id=db_scan_summary.id,
            query=finding.get("query_used", "unknown"),
            video_id=finding.get("video_id"),
            title=finding.get("title"),
            channel_title=finding.get("channel_title"),
            risk_score=finding.get("risk_score", 0),
            status=finding.get("status", "Unknown")
        )
        db.add(db_finding)
    
    db.commit()
    return db_scan_summary

def get_stats_today(db: Session) -> Dict[str, int]:
    today = datetime.utcnow().date()
    start_of_day = datetime(today.year, today.month, today.day)
    
    # Count from ScanResult (summaries) or ScanFinding (details)? 
    # Let's count total scans (summaries) and high risk findings (details)
    
    total_scans = db.query(models.ScanResult).filter(
        models.ScanResult.timestamp >= start_of_day
    ).count()
    
    high_risk = db.query(models.ScanFinding).filter(
        models.ScanFinding.timestamp >= start_of_day,
        models.ScanFinding.risk_score >= 50
    ).count()

    # Actual takedowns count
    takedowns = db.query(models.Takedown).filter(
        models.Takedown.created_at >= start_of_day
    ).count()
    
    return {
        "total_scans_today": total_scans,
        "high_risk_detected": high_risk,
        "takedowns_issued": takedowns,
        "system_status": "Operational"
    }

def create_takedown(db: Session, finding_id: int):
    # Check if exists
    existing = db.query(models.Takedown).filter(models.Takedown.scan_finding_id == finding_id).first()
    if existing:
        return existing
        
    db_takedown = models.Takedown(
        scan_finding_id=finding_id,
        status="Issued"
    )
    db.add(db_takedown)
    db.commit()
    db.refresh(db_takedown)
    return db_takedown
