"""Request and response shapes for /api/companies.

Pattern used for every resource:
  - <Name>Base:   fields shared by create and read
  - <Name>Create: what the client sends to create one
  - <Name>Update: every field optional, for PATCH (only sent fields change)
  - <Name>Read:   what the API returns, including id and timestamps
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.company import RemotePolicy


class CompanyBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    website: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=200)
    remote_policy: RemotePolicy = RemotePolicy.UNKNOWN
    notes: str | None = None


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    website: str | None = Field(default=None, max_length=500)
    location: str | None = Field(default=None, max_length=200)
    remote_policy: RemotePolicy | None = None
    notes: str | None = None


class CompanyRead(CompanyBase):
    # from_attributes lets Pydantic read values straight off a SQLAlchemy object.
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
