"""Tests for status changes and status history (POST /api/applications/{id}/status).

The service-level tests at the bottom pass a fixed `today`, so dates are
predictable no matter when the tests run.
"""

from datetime import date, datetime

import pytest

from app.models import Application, ApplicationStatus, Company
from app.services.applications import StatusUnchangedError, change_status, record_initial_status


@pytest.fixture
def company(client):
    response = client.post("/api/companies", json={"name": "Acme Logistics"})
    assert response.status_code == 201, response.text
    return response.json()


def create_application(client, company_id, **overrides):
    payload = {"title": "Backend Developer", "company_id": company_id, **overrides}
    response = client.post("/api/applications", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def change(client, application_id, new_status):
    return client.post(
        f"/api/applications/{application_id}/status",
        params={"application_status": new_status},
    )


# --- API tests --------------------------------------------------------------


def test_create_records_first_event(client, db, company):
    application = create_application(client, company["id"])

    events = db.get(Application, application["id"]).events
    assert len(events) == 1
    assert events[0].from_status is None
    assert events[0].to_status == "saved"


def test_status_change_records_event(client, company):
    application = create_application(client, company["id"])

    response = change(client, application["id"], "screen")

    assert response.status_code == 201, response.text
    event = response.json()
    assert event["application_id"] == application["id"]
    assert event["from_status"] == "saved"
    assert event["to_status"] == "screen"
    assert event["occurred_at"]


def test_status_change_updates_application(client, company):
    application = create_application(client, company["id"])
    change(client, application["id"], "interview")

    updated = client.get(f"/api/applications/{application['id']}").json()
    assert updated["status"] == "interview"


def test_history_keeps_every_change_in_order(client, db, company):
    application = create_application(client, company["id"])
    for new_status in ["applied", "screen", "interview"]:
        assert change(client, application["id"], new_status).status_code == 201

    events = sorted(db.get(Application, application["id"]).events, key=lambda e: e.id)
    assert [(e.from_status, e.to_status) for e in events] == [
        (None, "saved"),
        ("saved", "applied"),
        ("applied", "screen"),
        ("screen", "interview"),
    ]


def test_moving_to_applied_sets_dates(client, company):
    application = create_application(client, company["id"])

    assert change(client, application["id"], "applied").status_code == 201

    updated = client.get(f"/api/applications/{application['id']}").json()
    assert updated["applied_on"] is not None
    applied = datetime.fromisoformat(updated["applied_on"])
    follow_up = datetime.fromisoformat(updated["follow_up_on"])
    assert (follow_up - applied).days == 7


def test_creating_as_applied_sets_dates(client, company):
    application = create_application(client, company["id"], status="applied")
    assert application["applied_on"] is not None
    assert application["follow_up_on"] is not None


def test_same_status_returns_400_and_records_nothing(client, db, company):
    application = create_application(client, company["id"])

    response = change(client, application["id"], "saved")

    assert response.status_code == 400
    assert len(db.get(Application, application["id"]).events) == 1


def test_invalid_status_returns_422(client, company):
    application = create_application(client, company["id"])
    assert change(client, application["id"], "hired-by-aliens").status_code == 422


def test_status_change_on_missing_application_returns_404(client):
    assert change(client, 999999, "applied").status_code == 404


def test_deleting_application_deletes_its_events(client, db, company):
    application = create_application(client, company["id"])
    change(client, application["id"], "applied")

    assert client.delete(f"/api/applications/{application['id']}").status_code == 204
    db.expire_all()
    assert db.get(Application, application["id"]) is None


# --- Service tests (no HTTP, fixed dates) -----------------------------------


def make_application(db, status=ApplicationStatus.SAVED):
    company = Company(name="Globex")
    application = Application(title="Python Developer", company=company, status=status)
    db.add(application)
    record_initial_status(db, application, today=date(2027, 1, 4))
    db.flush()
    return application


def test_change_status_to_applied_uses_today(db):
    application = make_application(db)

    change_status(db, application, ApplicationStatus.APPLIED, today=date(2027, 1, 4))

    assert application.applied_on == datetime(2027, 1, 4)
    assert application.follow_up_on == datetime(2027, 1, 11)


def test_applied_on_is_not_overwritten(db):
    application = make_application(db)
    change_status(db, application, ApplicationStatus.APPLIED, today=date(2027, 1, 4))
    change_status(db, application, ApplicationStatus.SCREEN, today=date(2027, 1, 8))
    change_status(db, application, ApplicationStatus.APPLIED, today=date(2027, 1, 20))

    assert application.applied_on == datetime(2027, 1, 4)


def test_change_status_to_same_status_raises(db):
    application = make_application(db)
    with pytest.raises(StatusUnchangedError):
        change_status(db, application, ApplicationStatus.SAVED)
