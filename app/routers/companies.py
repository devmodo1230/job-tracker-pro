"""CRUD endpoints for companies: /api/companies"""

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.db import DbSession
from app.models import Company
from app.schemas.company import CompanyCreate, CompanyRead, CompanyUpdate

router = APIRouter(prefix="/api/companies", tags=["companies"])


def get_company_or_404(db: DbSession, company_id: int) -> Company:
    company = db.get(Company, company_id)
    if company is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Company not found")
    return company


def commit_or_409(db: DbSession) -> None:
    """Commit, turning a unique-name clash into a clean 409 instead of a 500."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "A company with that name already exists"
        ) from None


@router.get("", response_model=list[CompanyRead])
def list_companies(
    db: DbSession,
    q: str | None = Query(default=None, description="Case-insensitive name search"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    stmt = select(Company).order_by(Company.name).limit(limit).offset(offset)
    if q:
        normalized_name = func.replace(func.replace(Company.name, "'", ""), " ", "")
        cleaned_q = q.replace("'", "").replace(" ", "")
        stmt = stmt.where(normalized_name.ilike(f"%{cleaned_q}%"))
    return db.scalars(stmt).all()


@router.post("", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
def create_company(payload: CompanyCreate, db: DbSession):
    company = Company(**payload.model_dump())
    db.add(company)
    commit_or_409(db)
    db.refresh(company)
    return company


@router.get("/{company_id}", response_model=CompanyRead)
def get_company(company_id: int, db: DbSession):
    return get_company_or_404(db, company_id)


@router.patch("/{company_id}", response_model=CompanyRead)
def update_company(company_id: int, payload: CompanyUpdate, db: DbSession):
    company = get_company_or_404(db, company_id)
    # exclude_unset: only change fields the client actually sent.
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(company, field, value)
    commit_or_409(db)
    db.refresh(company)
    return company


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_company(company_id: int, db: DbSession):
    company = get_company_or_404(db, company_id)
    db.delete(company)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
