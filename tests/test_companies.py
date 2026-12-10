"""API tests for /api/companies. Each test starts with an empty database."""


def create_company(client, **overrides):
    payload = {"name": "Acme Logistics", "remote_policy": "remote", **overrides}
    response = client.post("/api/companies", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_company(client):
    company = create_company(client, location="Richmond, VA")

    assert company["id"] > 0
    assert company["name"] == "Acme Logistics"
    assert company["remote_policy"] == "remote"
    assert company["location"] == "Richmond, VA"
    assert company["created_at"]


def test_create_company_defaults_remote_policy_to_unknown(client):
    response = client.post("/api/companies", json={"name": "Globex"})
    assert response.json()["remote_policy"] == "unknown"


def test_create_company_rejects_blank_name(client):
    response = client.post("/api/companies", json={"name": ""})
    assert response.status_code == 422


def test_create_company_rejects_unknown_remote_policy(client):
    response = client.post("/api/companies", json={"name": "Globex", "remote_policy": "mars"})
    assert response.status_code == 422


def test_duplicate_name_returns_409(client):
    create_company(client)
    response = client.post("/api/companies", json={"name": "Acme Logistics"})
    assert response.status_code == 409


def test_list_companies_sorted_by_name(client):
    create_company(client, name="Zeta Corp")
    create_company(client, name="Alpha Inc")

    names = [c["name"] for c in client.get("/api/companies").json()]
    assert names == ["Alpha Inc", "Zeta Corp"]


def test_list_companies_search(client):
    create_company(client, name="Acme Logistics")
    create_company(client, name="Globex")

    results = client.get("/api/companies", params={"q": "acme"}).json()
    assert [c["name"] for c in results] == ["Acme Logistics"]


def test_get_company(client):
    company = create_company(client)
    response = client.get(f"/api/companies/{company['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Acme Logistics"


def test_get_missing_company_returns_404(client):
    assert client.get("/api/companies/999999").status_code == 404


def test_patch_only_changes_sent_fields(client):
    company = create_company(client, location="Richmond, VA")

    response = client.patch(f"/api/companies/{company['id']}", json={"remote_policy": "hybrid"})
    assert response.status_code == 200
    updated = response.json()
    assert updated["remote_policy"] == "hybrid"
    assert updated["location"] == "Richmond, VA"  # untouched


def test_delete_company(client):
    company = create_company(client)

    assert client.delete(f"/api/companies/{company['id']}").status_code == 204
    assert client.get(f"/api/companies/{company['id']}").status_code == 404
