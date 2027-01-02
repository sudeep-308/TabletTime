import os
import sys
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_tablettime.db"
os.environ["JWT_SECRET_KEY"] = "test-secret-key-for-tablettime-unit-tests"

BACKEND_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_ROOT))

import pytest
from fastapi.testclient import TestClient

from app.core.database import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


def _register(client: TestClient, full_name: str, email: str, role: str, password: str = "StrongPass123"):
    return client.post(
        "/auth/register",
        json={
            "full_name": full_name,
            "email": email,
            "phone_number": "+919876543210",
            "password": password,
            "role": role,
        },
    )


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_role_auth_connection_and_medicine_flow(client: TestClient):
    # Register sender and receiver
    sender_res = _register(client, "Asha Caregiver", "asha@example.com", "sender")
    assert sender_res.status_code == 201
    sender_token = sender_res.json()["access_token"]

    # Duplicate registration rejected
    dup_res = _register(client, "Asha Duplicate", "asha@example.com", "sender")
    assert dup_res.status_code == 409

    receiver_res = _register(client, "Raju Elder", "raju@example.com", "receiver")
    assert receiver_res.status_code == 201
    receiver_token = receiver_res.json()["access_token"]
    receiver_id = receiver_res.json()["user"]["user_id"]

    # Wrong login rejected
    bad_login = client.post(
        "/auth/login",
        json={"email": "asha@example.com", "password": "wrongpassword"},
    )
    assert bad_login.status_code == 401

    # Protected route without auth rejected
    assert client.get("/auth/me").status_code == 401

    # Receiver cannot generate invite
    assert client.post("/connections/invite", headers=_auth_headers(receiver_token)).status_code == 403

    # Sender generates invite and receiver joins
    invite_res = client.post("/connections/invite", headers=_auth_headers(sender_token))
    assert invite_res.status_code == 201
    code = invite_res.json()["invitation_code"]

    join_res = client.post(
        "/connections/join",
        json={"invitation_code": code},
        headers=_auth_headers(receiver_token),
    )
    assert join_res.status_code == 201
    conn_id = join_res.json()["connection_id"]
    assert join_res.json()["status"] == "pending"

    # Reusing invite code fails
    reuse_res = client.post(
        "/connections/join",
        json={"invitation_code": code},
        headers=_auth_headers(receiver_token),
    )
    assert reuse_res.status_code == 400

    # Cannot add medicine before connection accepted
    med_payload = {
        "receiver_id": receiver_id,
        "medicine_name": "Paracetamol",
        "dosage": "500 mg",
        "medicine_type": "tablet",
        "quantity": 10,
        "instructions": "After food",
        "start_date": "2027-01-02",
        "end_date": "2027-01-10",
    }
    unconnected_med = client.post("/medicines", json=med_payload, headers=_auth_headers(sender_token))
    assert unconnected_med.status_code == 403

    # Sender accepts connection
    accept_res = client.patch(
        f"/connections/{conn_id}/accept",
        headers=_auth_headers(sender_token),
    )
    assert accept_res.status_code == 200
    assert accept_res.json()["status"] == "accepted"

    # Sender adds medicine
    add_med = client.post("/medicines", json=med_payload, headers=_auth_headers(sender_token))
    assert add_med.status_code == 201
    med_id = add_med.json()["medicine_id"]

    # Receiver can view but cannot create or delete
    recv_list = client.get("/medicines", headers=_auth_headers(receiver_token))
    assert recv_list.status_code == 200
    assert len(recv_list.json()) == 1
    assert client.post("/medicines", json=med_payload, headers=_auth_headers(receiver_token)).status_code == 403
    assert client.delete(f"/medicines/{med_id}", headers=_auth_headers(receiver_token)).status_code == 403

    # Sender updates status and deletes
    status_res = client.patch(
        f"/medicines/{med_id}/status",
        json={"status": "discontinued"},
        headers=_auth_headers(sender_token),
    )
    assert status_res.status_code == 200
    assert status_res.json()["status"] == "discontinued"

    del_res = client.delete(f"/medicines/{med_id}", headers=_auth_headers(sender_token))
    assert del_res.status_code == 200

    # Logout revokes access token
    logout_res = client.post("/auth/logout", headers=_auth_headers(sender_token))
    assert logout_res.status_code == 200
    assert client.get("/auth/me", headers=_auth_headers(sender_token)).status_code == 401


def test_scheduling_notifications_tracking_and_dashboard(client: TestClient):
    sender_token = _register(client, "Sender User", "s2@example.com", "sender").json()["access_token"]
    recv_res = _register(client, "Receiver User", "r2@example.com", "receiver")
    receiver_token = recv_res.json()["access_token"]
    receiver_id = recv_res.json()["user"]["user_id"]

    code = client.post("/connections/invite", headers=_auth_headers(sender_token)).json()["invitation_code"]
    conn_id = client.post(
        "/connections/join",
        json={"invitation_code": code},
        headers=_auth_headers(receiver_token),
    ).json()["connection_id"]
    client.patch(f"/connections/{conn_id}/accept", headers=_auth_headers(sender_token))

    med_id = client.post(
        "/medicines",
        json={
            "receiver_id": receiver_id,
            "medicine_name": "Metformin",
            "dosage": "500 mg",
            "medicine_type": "tablet",
            "quantity": 30,
            "instructions": "After breakfast",
        },
        headers=_auth_headers(sender_token),
    ).json()["medicine_id"]

    # Feature 6: create schedule
    sched_res = client.post(
        "/schedules",
        json={
            "medicine_id": med_id,
            "reminder_time": "08:00:00",
            "frequency": "daily",
            "timezone_name": "UTC",
            "start_date": "2027-01-01",
            "end_date": "2027-01-31",
        },
        headers=_auth_headers(sender_token),
    )
    assert sched_res.status_code == 201
    sched_id = sched_res.json()["schedule_id"]

    # Feature 7: register device and send test notification
    assert client.post(
        "/notifications/register-device",
        json={"device_token": "sample-fcm-device-token-12345", "platform": "android"},
        headers=_auth_headers(receiver_token),
    ).status_code == 201
    notif_res = client.post(
        "/notifications/test",
        json={"title": "Test", "message": "Hello"},
        headers=_auth_headers(receiver_token),
    )
    assert notif_res.status_code == 201
    notif_id = notif_res.json()["notification_id"]
    assert client.patch(
        f"/notifications/{notif_id}/read",
        headers=_auth_headers(receiver_token),
    ).status_code == 200

    # Feature 8: log taken + missed occurrences
    assert client.post(
        "/medication-logs",
        json={
            "schedule_id": sched_id,
            "scheduled_at": "2027-01-02T08:00:00Z",
            "status": "taken",
        },
        headers=_auth_headers(receiver_token),
    ).status_code == 201
    assert client.post(
        "/medication-logs",
        json={
            "schedule_id": sched_id,
            "scheduled_at": "2027-01-03T08:00:00Z",
            "status": "missed",
        },
        headers=_auth_headers(sender_token),
    ).status_code == 201

    # Feature 9: adherence dashboard (1 taken / 2 due = 50%)
    dash = client.get(
        f"/dashboard/adherence?receiver_id={receiver_id}",
        headers=_auth_headers(sender_token),
    )
    assert dash.status_code == 200
    assert dash.json()["taken"] == 1
    assert dash.json()["total_due"] == 2
    assert dash.json()["adherence_rate"] == 50.0
