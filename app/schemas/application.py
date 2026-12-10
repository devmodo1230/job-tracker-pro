"""Request and response shapes for /api/companies.

Pattern used for every resource:
  - <Name>Base:   fields shared by create and read
  - <Name>Create: what the client sends to create one
  - <Name>Update: every field optional, for PATCH (only sent fields change)
  - <Name>Read:   what the API returns, including id and timestamps
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, model_validator

from app.models.application import ApplicationStatus, RemotePolicy


class ApplicationBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    company_id: PositiveInt
    url: str | None = Field(default=None, max_length=500)
    source: str | None = Field(default=None, max_length=200)
    work_mode: RemotePolicy = RemotePolicy.UNKNOWN
    salary_min: PositiveInt | None = None
    salary_max: PositiveInt | None = None
    status: ApplicationStatus = ApplicationStatus.SAVED
    applied_on: datetime | None = None
    follow_up_on: datetime | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_salary_range(self):
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_max < self.salary_min
        ):
            raise ValueError("salary_max must be greater than or equal to salary_min")
        return self


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    company_id: PositiveInt | None = None
    url: str | None = Field(default=None, max_length=500)
    source: str | None = Field(default=None, max_length=200)
    work_mode: RemotePolicy | None = None
    salary_min: PositiveInt | None = None
    salary_max: PositiveInt | None = None
    applied_on: datetime | None = None
    follow_up_on: datetime | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def validate_salary_range(self):
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_max < self.salary_min
        ):
            raise ValueError("salary_max must be greater than or equal to salary_min")
        return self


class ApplicationRead(ApplicationBase):
    # from_attributes lets Pydantic read values straight off a SQLAlchemy object.
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class ApplicationEventRead(BaseModel):
    id: int
    application_id: int
    from_status: ApplicationStatus | None
    to_status: ApplicationStatus
    occurred_at: datetime
