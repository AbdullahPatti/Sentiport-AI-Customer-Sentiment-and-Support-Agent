from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from ..database import get_db
from .auth import get_current_user
from ..anomaly import detect_anomalies
from .. import models

router = APIRouter()


@router.get('/summary')
async def get_summary(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total_complaints = db.query(models.Complaints).filter(models.Complaints.user_id == current_user.id).count()
    closed_complaints = db.query(models.Complaints).filter(
        models.Complaints.user_id == current_user.id,
        models.Complaints.status == 'closed',
    ).count()
    unresolved_complaints = total_complaints - closed_complaints

    return {
        'total_complaints': total_complaints,
        'closed_complaints': closed_complaints,
        'unresolved_complaints': unresolved_complaints,
    }


@router.get('/trends')
async def get_trends(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trends = (
        db.query(models.Complaints.complaint_type, models.Complaints.status, func.count(models.Complaints.id))
        .filter(models.Complaints.user_id == current_user.id)
        .group_by(models.Complaints.complaint_type, models.Complaints.status)
        .all()
    )
    trend_data = {}
    for complaint_type, status, count in trends:
        if complaint_type not in trend_data:
            trend_data[complaint_type] = {}
        trend_data[complaint_type][status] = count

    return trend_data


@router.get('/anomalies')
async def get_anomalies(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    driver_complaints = (
        db.query(models.Complaints.driver_id, func.count(models.Complaints.id).label('complaint_count'))
        .filter(models.Complaints.user_id == current_user.id)
        .group_by(models.Complaints.driver_id)
        .all()
    )

    if not driver_complaints:
        return {'anomalies': []}

    driver_ids = [record.driver_id or 'unknown' for record in driver_complaints]
    driver_matrix = [[record.complaint_count] for record in driver_complaints]
    anomalies = detect_anomalies(driver_matrix, driver_ids)

    return {'anomalies': anomalies}
