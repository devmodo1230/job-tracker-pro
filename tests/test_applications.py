"""API tests for /api/applications. Each test starts with an empty database."""


def create_company(client, **overrides):
    c_payload = {"name": "Acme Logistics", "remote_policy": "remote", **overrides}
    response = client.post("/api/companies", json=c_payload)
    return response.json()


def create_application(client, company_id, **overrides):
    payload = {
        "title": "Test Application",
        "company_id": company_id,
        "work_mode": "remote",
        "status": "applied",
        **overrides,
    }
    response = client.post("/api/applications", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_application(client):
    company = create_company(client)
    application = create_application(
        client,
        company["id"],
        url="johnsworkshop.com",
        source="LinkedIn",
    )

    assert application["id"] > 0
    assert application["title"] == "Test Application"
    assert application["url"] == "johnsworkshop.com"
    assert application["source"] == "LinkedIn"
    assert application["work_mode"] == "remote"
    assert application["status"] == "applied"
    assert application["created_at"]


def test_create_application_remote_policy_unknown(client):
    company = create_company(client)
    response = client.post(
        "/api/applications",
        json={"title": "Testing", "company_id": company["id"], "status": "saved"},
    )
    print(response.json())
    assert response.json()["work_mode"] == "unknown"


def test_create_application_status_saved(client):
    company = create_company(client)
    response = client.post(
        "/api/applications",
        json={"title": "Testing", "company_id": company["id"], "work_mode": "remote"},
    )
    assert response.json()["status"] == "saved"


def test_create_application_invalid_name(client):
    company = create_company(client)
    response = client.post(
        "/api/applications",
        json={"title": "", "company_id": company["id"]},
    )
    assert response.status_code == 422


def test_create_application_invalid_policy(client):
    company = create_company(client)
    response = client.post(
        "/api/applications",
        json={"title": "Testing", "company_id": company["id"], "work_mode": "invalid"},
    )
    assert response.status_code == 422


def test_create_application_invalid_status(client):
    company = create_company(client)
    response = client.post(
        "/api/applications",
        json={"title": "Testing", "company_id": company["id"], "status": "invalid"},
    )
    assert response.status_code == 422


def test_create_application_invalid_salary_range(client):
    company = create_company(client)
    response = client.post(
        "/api/applications",
        json={
            "title": "Testing",
            "company_id": company["id"],
            "salary_min": 100,
            "salary_max": 50,
        },
    )
    assert response.status_code == 422


def test_create_application_negative_salaries(client):
    company = create_company(client)
    response = client.post(
        "/api/applications",
        json={
            "title": "Testing",
            "company_id": company["id"],
            "salary_min": -100,
            "salary_max": -50,
        },
    )
    assert response.status_code == 422


def test_create_application_invalid_company_id(client):
    create_company(client)
    response = client.post(
        "/api/applications",
        json={"title": "Testing", "company_id": -1},
    )
    assert response.status_code == 422


def test_create_application_missing_company_returns_404(client):
    response = client.post(
        "/api/applications",
        json={"title": "Testing", "company_id": 999999},
    )
    assert response.status_code == 404


def test_update_application(client):
    company = create_company(client)
    application = create_application(client, company["id"], salary_min=50000)

    response = client.patch(f"/api/applications/{application['id']}", json={"work_mode": "hybrid"})
    assert response.status_code == 200
    updated = response.json()
    assert updated["work_mode"] == "hybrid"
    assert updated["salary_min"] == 50000


def test_get_application(client):
    company = create_company(client)
    application = create_application(client, company["id"])
    response = client.get(f"/api/applications/{application['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == application["id"]


def test_get_applications_all(client):
    company = create_company(client)
    application = create_application(client, company["id"])
    response = client.get("/api/applications")
    assert response.status_code == 200
    assert any(a["id"] == application["id"] for a in response.json())


def test_missing_application_returns_404(client):
    assert client.get("/api/applications/999999").status_code == 404


def test_delete_application(client):
    company = create_company(client)
    application = create_application(client, company["id"])
    assert client.delete(f"/api/applications/{application['id']}").status_code == 204
    assert client.get(f"/api/applications/{application['id']}").status_code == 404
