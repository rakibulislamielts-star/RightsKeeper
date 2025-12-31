from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.db.database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    credits = Column(Integer, default=3)
    
    scan_results = relationship("ScanResult", back_populates="user")


class ScanResult(Base):
    """
    Summary of a scan performed by a user.
    """
    __tablename__ = "scan_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    original_video_url = Column(String)
    found_copies_count = Column(Integer, default=0)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="scan_results")
    findings = relationship("ScanFinding", back_populates="scan_result")


class ScanFinding(Base):
    """
    Detailed finding for a specific video found during a scan.
    Renamed from old 'ScanResult' to avoid conflict.
    """
    __tablename__ = "scan_findings"

    id = Column(Integer, primary_key=True, index=True)
    scan_result_id = Column(Integer, ForeignKey("scan_results.id"))
    
    query = Column(String, index=True) # The search query used
    video_id = Column(String)
    title = Column(String)
    channel_title = Column(String)
    risk_score = Column(Integer)
    status = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    scan_result = relationship("ScanResult", back_populates="findings")
    takedown = relationship("Takedown", back_populates="finding", uselist=False)


class Takedown(Base):
    __tablename__ = "takedowns"

    id = Column(Integer, primary_key=True, index=True)
    scan_finding_id = Column(Integer, ForeignKey("scan_findings.id"))
    status = Column(String, default="Pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    finding = relationship("ScanFinding", back_populates="takedown")

