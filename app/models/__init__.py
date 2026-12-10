"""SQLAlchemy models (database tables), one module per table.

Import every model here so Alembic's autogenerate can see it.

Milestone 2 adds: application.py, application_event.py
Milestone 3 adds: contact.py, outreach.py, post.py, weekly_target.py
"""

from app.models.application import Application, ApplicationStatus
from app.models.application_event import ApplicationEvent
from app.models.company import Company, RemotePolicy

__all__ = ["Company", "RemotePolicy", "Application", "ApplicationStatus", "ApplicationEvent"]
