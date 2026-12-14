import datetime
import os
import tempfile
import uuid
from pathlib import Path

import jwt
import pytest
from sqlalchemy.engine import URL

_test_database_path = Path(tempfile.gettempdir()) / f"urbanrise-tests-{uuid.uuid4().hex}.db"
os.environ["DATABASE_URL"] = URL.create("sqlite", database=str(_test_database_path)).render_as_string()
os.environ["SECRET_KEY"] = "test-only-secret-key"
os.environ["APP_ENV"] = "test"
os.environ["SEED_DEMO_DATA"] = "0"

import main


def _authorization_header(user):
    token = jwt.encode(
        {
            "user_id": user.id,
            "role": user.role,
            "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1),
        },
        main.app.config["SECRET_KEY"],
        algorithm="HS256",
    )
    return {"Authorization": f"Bearer {token}"}


def _successful_email(email, otp):
    return bool(email and otp)


@pytest.fixture(scope="session", autouse=True)
def _close_test_database():
    yield
    main.database.engine.dispose()
    if _test_database_path.exists():
        _test_database_path.unlink()


@pytest.fixture
def api(monkeypatch):
    monkeypatch.setattr(main, "send_otp_email", _successful_email)
    db = main.database.SessionLocal()
    try:
        db.query(main.models.Complaint).delete(synchronize_session=False)
        db.query(main.models.Staff).delete(synchronize_session=False)
        db.query(main.models.User).delete(synchronize_session=False)
        admin = main.models.User(name="Admin", email="admin@example.test", role="admin")
        resident = main.models.User(name="Resident One", email="one@example.test", role="resident")
        other_resident = main.models.User(name="Resident Two", email="two@example.test", role="resident")
        guard = main.models.User(name="Guard", email="guard@example.test", role="guard")
        db.add_all([admin, resident, other_resident, guard])
        db.flush()
        db.add_all(
            [
                main.models.Complaint(
                    id="CP-ONE",
                    name=resident.name,
                    email=resident.email,
                    apartment_number="A-101",
                    category="Plumbing",
                    complaint_description="Leak",
                    status="Pending",
                    created_at="2026-12-01",
                ),
                main.models.Complaint(
                    id="CP-TWO",
                    name=other_resident.name,
                    email=other_resident.email,
                    apartment_number="B-202",
                    category="Electrical",
                    complaint_description="Light",
                    status="Pending",
                    created_at="2026-12-02",
                ),
            ]
        )
        db.commit()
        headers = {
            "admin": _authorization_header(admin),
            "resident": _authorization_header(resident),
            "other_resident": _authorization_header(other_resident),
            "guard": _authorization_header(guard),
        }
    finally:
        db.close()
    return {"client": main.app.test_client(), "headers": headers}


def test_new_accounts_cannot_register_as_admin_and_resident_otp_is_one_time(api):
    client = api["client"]
    forbidden = client.post(
        "/api/send-otp",
        json={"email": "new-admin@example.test", "name": "New Admin", "role": "admin"},
    )
    assert forbidden.status_code == 403

    sent_otps = []
    main.send_otp_email = lambda email, otp: (sent_otps.append(otp), bool(email))[1]
    registered = client.post(
        "/api/send-otp",
        json={"email": "new-resident@example.test", "name": "New Resident"},
    )
    assert registered.status_code == 200
    assert len(sent_otps) == 1

    verified = client.post(
        "/api/verify-otp",
        json={"email": "new-resident@example.test", "otp": sent_otps[0]},
    )
    assert verified.status_code == 200
    assert verified.get_json()["role"] == "resident"

    reused = client.post(
        "/api/verify-otp",
        json={"email": "new-resident@example.test", "otp": sent_otps[0]},
    )
    assert reused.status_code == 401


def test_malformed_auth_requests_and_fake_token_are_rejected(api):
    client = api["client"]
    assert client.post("/api/send-otp", data="not-json").status_code == 400
    assert client.get(
        "/api/complaints",
        headers={"Authorization": "Bearer fake-jwt-token-12345"},
    ).status_code == 401


def test_admin_apis_reject_residents_and_guards_but_allow_admin(api):
    client = api["client"]
    assert client.get("/api/blocks", headers=api["headers"]["resident"]).status_code == 403
    assert client.get("/api/staff", headers=api["headers"]["guard"]).status_code == 403
    assert client.get("/api/blocks", headers=api["headers"]["admin"]).status_code == 200


def test_resident_complaints_are_scoped_to_authenticated_email(api):
    client = api["client"]
    response = client.get("/api/complaints", headers=api["headers"]["resident"])
    assert response.status_code == 200
    assert [item["id"] for item in response.get_json()] == ["CP-ONE"]

    admin_response = client.get("/api/complaints", headers=api["headers"]["admin"])
    assert admin_response.status_code == 200
    assert {item["id"] for item in admin_response.get_json()} == {"CP-ONE", "CP-TWO"}


def test_complaint_submission_uses_authenticated_resident_identity(api):
    client = api["client"]
    payload = {
        "name": "Spoofed Name",
        "email": "someone-else@example.test",
        "apartment_number": "A-101",
        "category": "Maintenance",
        "complaint_description": "Please inspect the elevator.",
    }
    assert client.post("/api/complaints", json=payload).status_code == 401

    response = client.post(
        "/api/complaints",
        json=payload,
        headers=api["headers"]["resident"],
    )
    assert response.status_code == 201
    assert response.get_json()["name"] == "Resident One"
    assert response.get_json()["email"] == "one@example.test"

    missing_fields = client.post(
        "/api/complaints",
        json={"category": "Maintenance"},
        headers=api["headers"]["resident"],
    )
    assert missing_fields.status_code == 400


def test_only_admin_can_update_or_delete_complaints_and_only_status_is_mutable(api):
    client = api["client"]
    resident_headers = api["headers"]["resident"]
    assert client.put(
        "/api/complaints/CP-ONE",
        json={"status": "Resolved"},
        headers=resident_headers,
    ).status_code == 403
    assert client.delete("/api/complaints/CP-ONE", headers=resident_headers).status_code == 403

    invalid_status = client.put(
        "/api/complaints/CP-ONE",
        json={"status": "Closed"},
        headers=api["headers"]["admin"],
    )
    assert invalid_status.status_code == 400

    updated = client.put(
        "/api/complaints/CP-ONE",
        json={"status": "Resolved", "email": "changed@example.test"},
        headers=api["headers"]["admin"],
    )
    assert updated.status_code == 200
    assert updated.get_json()["status"] == "Resolved"
    assert updated.get_json()["email"] == "one@example.test"

    deleted = client.delete("/api/complaints/CP-TWO", headers=api["headers"]["admin"])
    assert deleted.status_code == 200


def test_staff_serializer_does_not_expose_passcodes():
    staff = main.models.Staff(empId="SEC-999", passcode="do-not-return")
    assert "passcode" not in staff.to_dict()


def test_admin_accounts_are_created_through_the_local_cli():
    runner = main.app.test_cli_runner()
    existing_resident = runner.invoke(
        args=[
            "create-admin",
            "--email",
            "one@example.test",
            "--name",
            "Promoted Resident",
        ]
    )
    assert existing_resident.exit_code != 0

    created = runner.invoke(
        args=[
            "create-admin",
            "--email",
            "cli-admin@example.test",
            "--name",
            "CLI Administrator",
        ]
    )
    assert created.exit_code == 0
    db = main.database.SessionLocal()
    try:
        user = db.query(main.models.User).filter_by(email="cli-admin@example.test").one()
        assert user.role == "admin"
    finally:
        db.close()
