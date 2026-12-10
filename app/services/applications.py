"""Status logic for applications.

Status only changes through these functions, so every change is recorded as
an ApplicationEvent. They add to the session but never commit: the caller
commits once, so the status change and its event are saved together or not
at all.
"""

from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from app.models import Application, ApplicationEvent, ApplicationStatus

FOLLOW_UP_DAYS = 7


class StatusUnchangedError(ValueError):
    """Raised when an application is moved to the status it already has."""


def _apply_status_side_effects(application: Application, today: date) -> None:
    """Moving to applied stamps applied_on (if empty) and schedules a follow-up."""
    if application.status == ApplicationStatus.APPLIED and application.applied_on is None:
        application.applied_on = datetime.combine(today, time.min)
        application.follow_up_on = datetime.combine(
            today + timedelta(days=FOLLOW_UP_DAYS), time.min
        )


def record_initial_status(
    db: Session, application: Application, today: date | None = None
) -> ApplicationEvent:
    """Record the first event for a new application (from_status is None)."""
    _apply_status_side_effects(application, today or date.today())
    event = ApplicationEvent(from_status=None, to_status=application.status)
    application.events.append(event)
    db.add(application)
    return event


def change_status(
    db: Session,
    application: Application,
    new_status: ApplicationStatus,
    today: date | None = None,
) -> ApplicationEvent:
    """Move an application to new_status and record the change."""
    if application.status == new_status:
        raise StatusUnchangedError(f"Application is already {new_status.value}")

    event = ApplicationEvent(from_status=application.status, to_status=new_status)
    application.status = new_status
    _apply_status_side_effects(application, today or date.today())
    application.events.append(event)
    db.add(application)
    return event
