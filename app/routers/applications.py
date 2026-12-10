"""CRUD endpoints for applications: /api/applications"""

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.db import DbSession
from app.models import Application
from app.schemas.application import (
    ApplicationCreate,
    ApplicationEventRead,
    ApplicationRead,
    ApplicationUpdate,
)
from app.models.application import ApplicationStatus
from app.models.application_event import ApplicationEvent

router = APIRouter(prefix="/api/applications", tags=["applications"])

def get_application_or_404(db: DbSession, application_id: int):
    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    return application

def commit_or_409(db: DbSession):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Application conflicts with an existing record"
        ) from None

def check_company_exists(db: DbSession, company_id: int):
    from app.models import Company
    if db.get(Company, company_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Company not found")

def update_status(db: DbSession, application_id: int, to_status: ApplicationStatus):
    application = get_application_or_404(db, application_id)
    if application.status == to_status:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Application already has this status")
    application.status = to_status
    if to_status == ApplicationStatus.APPLIED:
        application.applied_on = func.now()
        application.follow_up_on = func.now() + func.make_interval(days=7)
    commit_or_409(db)
    db.refresh(application)
    return application

@router.get("", response_model=list[ApplicationRead])
def list_applications(
    db: DbSession,
    q: str | None = Query(default=None, description="Case-insensitive name search"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    stmt = select(Application).order_by(Application.title).limit(limit).offset(offset)
    if q:
        normalized_name = func.replace(func.replace(Application.title, " ", ""), "'", "")
        cleaned_q = q.replace(" ", "").replace("'", "")
        stmt = stmt.where(normalized_name.ilike(f"%{cleaned_q}%"))
    return db.scalars(stmt).all()


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(payload: ApplicationCreate, db: DbSession):

    check_company_exists(db, payload.company_id)
    db_application = Application(**payload.model_dump())
    db.add(db_application)
    commit_or_409(db)
    db.refresh(db_application)
    return db_application


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(application_id: int, db: DbSession):
    return get_application_or_404(db, application_id)


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(application_id: int, payload: ApplicationUpdate, db: DbSession):
    application = get_application_or_404(db, application_id)
    if payload.company_id is not None:
        check_company_exists(db, payload.company_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(application, key, value)
    commit_or_409(db)
    db.refresh(application)
    return application


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(application_id: int, db: DbSession):
    application = get_application_or_404(db, application_id)
    db.delete(application)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{application_id}/status", response_model=ApplicationEventRead, status_code=status.HTTP_201_CREATED)
def update_application_status(application_id: int, application_status: ApplicationStatus, db: DbSession):
    application = get_application_or_404(db, application_id)
    from_status = application.status
    update_status(db, application_id, application_status)
    db_application_event = ApplicationEvent(
        application_id=application_id,
        from_status=from_status,
        to_status=application_status,
        occurred_at=func.now(),
    )
    db.add(db_application_event)
    commit_or_409(db)
    db.refresh(db_application_event)
    return db_application_event