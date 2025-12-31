from sqlalchemy.orm import Session
from typing import Dict, Any
from app.db import crud

class StatsService:
    @staticmethod
    def get_dashboard_stats(db: Session) -> Dict[str, Any]:
        """
        Returns statistics for the dashboard from the database.
        """
        return crud.get_stats_today(db)
