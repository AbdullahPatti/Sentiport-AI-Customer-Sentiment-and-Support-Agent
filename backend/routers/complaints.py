from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..database import get_db
from .auth import get_current_user
from .. import llm_agent, models, nlp

router = APIRouter()


class ComplaintCreate(BaseModel):
    customer_name: str
    complaint_text: str
    driver_id: Optional[str] = None


class ComplaintAnalysisResult(BaseModel):
    complaint_type: str
    sentiment: str
    urgency_score: float


class ComplaintResponse(BaseModel):
    complaint_id: int
    customer_name: str
    complaint_text: str
    analysis: ComplaintAnalysisResult
    draft_response: str
    status: str
    driver_id: Optional[str] = None

    class Config:
        from_attributes = True


def complaint_to_response(complaint: models.Complaints) -> ComplaintResponse:
    return ComplaintResponse(
        complaint_id=complaint.id,
        customer_name=complaint.customer_name,
        complaint_text=complaint.complaint_text,
        analysis=ComplaintAnalysisResult(
            complaint_type=complaint.complaint_type or 'general complaint',
            sentiment=complaint.sentiment or 'neutral',
            urgency_score=complaint.urgency_score or 0.0,
        ),
        draft_response=complaint.draft_response or '',
        status=complaint.status,
        driver_id=complaint.driver_id,
    )


@router.post('', response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
def submit_complaint(
    payload: ComplaintCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    analysis = nlp.run_pipeline(payload.complaint_text)

    try:
        draft_response = llm_agent.generate_draft(
            payload.complaint_text,
            analysis['complaint_type'],
            analysis['sentiment'],
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f'Failed to generate draft response: {exc}',
        ) from exc

    complaint = models.Complaints(
        customer_name=payload.customer_name,
        complaint_text=payload.complaint_text,
        complaint_type=analysis['complaint_type'],
        sentiment=analysis['sentiment'],
        urgency_score=analysis['urgency_score'],
        draft_response=draft_response,
        driver_id=payload.driver_id,
        user_id=current_user.id,
    )

    db.add(complaint)
    db.commit()
    db.refresh(complaint)

    return complaint_to_response(complaint)


@router.get('', response_model=list[ComplaintResponse])
def get_complaints(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    complaints = db.query(models.Complaints).filter(models.Complaints.user_id == current_user.id).all()
    return [complaint_to_response(complaint) for complaint in complaints]


@router.get('/{complaint_id}', response_model=ComplaintResponse)
def get_complaint(
    complaint_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    complaint = db.query(models.Complaints).filter(
        models.Complaints.id == complaint_id,
        models.Complaints.user_id == current_user.id,
    ).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Complaint with ID {complaint_id} not found',
        )
    return complaint_to_response(complaint)


@router.patch('/{complaint_id}/status', response_model=ComplaintResponse)
def update_complaint_status(
    complaint_id: int,
    new_status: str,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    complaint = db.query(models.Complaints).filter(
        models.Complaints.id == complaint_id,
        models.Complaints.user_id == current_user.id,
    ).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Complaint with ID {complaint_id} not found',
        )

    valid_transitions = {
        'new': ['in_progress', 'closed'],
        'in_progress': ['awaiting_customer', 'closed'],
        'awaiting_customer': ['closed'],
        'closed': [],
    }

    if new_status not in valid_transitions.get(complaint.status, []):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f'Invalid status transition from {complaint.status} to {new_status}',
        )

    complaint.status = new_status
    db.commit()
    db.refresh(complaint)

    return complaint_to_response(complaint)


@router.patch('/{complaint_id}/send-response', response_model=ComplaintResponse)
def send_response(
    complaint_id: int,
    edited_response: Optional[str] = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    complaint = db.query(models.Complaints).filter(
        models.Complaints.id == complaint_id,
        models.Complaints.user_id == current_user.id,
    ).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Complaint with ID {complaint_id} not found',
        )

    if edited_response:
        complaint.draft_response = edited_response

    complaint.status = 'awaiting_customer'
    db.commit()
    db.refresh(complaint)

    return complaint_to_response(complaint)
