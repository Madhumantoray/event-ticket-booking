from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
import pytest
from app.db.session import get_db
from app.main import app
from app.models.user import User
from app.core.security import hash_password

@pytest.fixture
def client(db_engine):
    factory = sessionmaker(bind=db_engine, autoflush=False, expire_on_commit=False)
    def override_get_db():
        session = factory()
        try:
            yield session
        finally:
            session.close()
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def register(c, email="person@example.com", password="long-password-123"):
    return c.post("/api/auth/register", json={"email": email, "password": password})

def login(c, email="person@example.com", password="long-password-123"):
    r = c.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}

def admin_headers(engine, c):
    factory = sessionmaker(bind=engine)
    with factory() as db:
        db.add(User(email="admin@example.com", password_hash=hash_password("admin-password-123"), role="admin"))
        db.commit()
    return login(c, "admin@example.com", "admin-password-123")

def event_payload(code="GIG-100", seats=8, starts_at=None):
    starts_at = starts_at or datetime.now(timezone.utc) + timedelta(days=30)
    return {"code":code,"name":"Live Jazz","venue":"Town Hall","category":"concert",
            "starts_at":starts_at.isoformat(),"ticket_price":"450.00","seats_available":seats}

def test_auth_registration_login_and_role_escalation(client):
    r = register(client, "new@example.com")
    assert r.status_code == 201 and r.json()["role"] == "user"
    # A caller-supplied role is never used by public registration.
    r = client.post("/api/auth/register", json={"email":"attacker@example.com","password":"long-password-123","role":"admin"})
    assert r.status_code == 201 and r.json()["role"] == "user"
    assert client.post("/api/auth/login", json={"email":"new@example.com","password":"wrong-password"}).status_code == 401
    assert login(client, "new@example.com")

def test_event_crud_is_admin_only_and_duplicate_codes_conflict(db_engine, client):
    register(client)
    user = login(client)
    payload = event_payload()
    assert client.post("/api/events", json=payload, headers=user).status_code == 403
    assert client.put("/api/events/1", json={"name":"Nope"}, headers=user).status_code == 403
    assert client.delete("/api/events/1", headers=user).status_code == 403
    admin = admin_headers(db_engine, client)
    created = client.post("/api/events", json=payload, headers=admin)
    assert created.status_code == 201
    event_id = created.json()["id"]
    assert client.post("/api/events", json=payload, headers=admin).status_code == 409
    assert client.get(f"/api/events/{event_id}", headers=user).status_code == 200
    assert client.put(f"/api/events/{event_id}", json={"name":"Jazz Night"}, headers=admin).json()["name"] == "Jazz Night"
    assert client.delete(f"/api/events/{event_id}", headers=admin).status_code == 204

def test_search_filters_and_validates_ranges(db_engine, client):
    register(client)
    user = login(client)
    admin = admin_headers(db_engine, client)
    client.post("/api/events", json=event_payload("SEARCH-1"), headers=admin)
    client.post("/api/events", json={**event_payload("SEARCH-2"),"name":"Tech Summit","category":"conference","ticket_price":"1200.00"},headers=admin)
    r = client.get("/api/events/search",params={"name":"jazz","venue":"town","category":"concert","min_price":"400","max_price":"500"},headers=user)
    assert r.status_code == 200 and [e["code"] for e in r.json()] == ["SEARCH-1"]
    assert client.get("/api/events/search?min_price=500&max_price=100",headers=user).status_code == 422

def test_booking_validation_insufficient_seats_and_owner_cancellation(db_engine, client):
    register(client)
    owner = login(client)
    register(client, "other@example.com")
    other = login(client, "other@example.com")
    admin = admin_headers(db_engine, client)
    event_id = client.post("/api/events",json=event_payload("BOOK-1",seats=2),headers=admin).json()["id"]
    for invalid in (0, 1.5, "1", True):
        assert client.post(f"/api/events/{event_id}/book",json={"tickets":invalid},headers=owner).status_code == 422
    assert client.post(f"/api/events/{event_id}/book",json={"tickets":3},headers=owner).status_code == 409
    booked = client.post(f"/api/events/{event_id}/book",json={"tickets":2},headers=owner)
    assert booked.status_code == 201
    booking_id = booked.json()["id"]
    assert client.post(f"/api/bookings/{booking_id}/cancel",headers=other).status_code == 403
    assert client.post(f"/api/bookings/{booking_id}/cancel",headers=owner).status_code == 200
    assert client.post(f"/api/bookings/{booking_id}/cancel",headers=owner).status_code == 409
    assert client.get(f"/api/events/{event_id}",headers=owner).json()["seats_available"] == 2

def test_past_events_cannot_be_booked(db_engine, client):
    register(client)
    owner = login(client)
    admin = admin_headers(db_engine, client)
    past = event_payload("PAST-1", starts_at=datetime.now(timezone.utc)-timedelta(days=1))
    event_id = client.post("/api/events",json=past,headers=admin).json()["id"]
    assert client.post(f"/api/events/{event_id}/book",json={"tickets":1},headers=owner).status_code == 409

@pytest.mark.parametrize("path", ["/api/events", "/api/bookings/me"])
def test_protected_routes_require_token(client, path):
    assert client.get(path).status_code == 401



def test_registration_rejects_password_over_bcrypt_byte_limit(client):
    # 37 two-byte characters exceed bcrypt's 72-byte input limit.
    response = register(client, "too-long@example.com", "é" * 37)
    assert response.status_code == 422


def test_duplicate_registration_is_case_insensitive(client):
    assert register(client, "Duplicate@example.com").status_code == 201
    duplicate = register(client, "DUPLICATE@example.com")
    assert duplicate.status_code == 409


def test_login_with_overlong_password_fails_cleanly(client):
    register(client, "safe@example.com")
    response = client.post(
        "/api/auth/login",
        json={"email": "safe@example.com", "password": "é" * 37},
    )
    assert response.status_code == 401



def test_booking_route_contract_and_add_seats_json_body(db_engine, client):
    register(client)
    user = login(client)
    admin = admin_headers(db_engine, client)
    event_id = client.post("/api/events", json=event_payload("CONTRACT-1", seats=2), headers=admin).json()["id"]

    assert client.post(f"/api/bookings/{event_id}/book", json={"tickets": 1}, headers=user).status_code == 404
    assert client.post(f"/api/events/{event_id}/book", json={"tickets": 1}, headers=user).status_code == 201
    assert client.post(f"/api/events/{event_id}/add-seats", json={"seats": 2}, headers=user).status_code == 403
    assert client.post(f"/api/events/{event_id}/book", json={"tickets": 1}).status_code == 401

    assert client.post(f"/api/events/{event_id}/add-seats?seats=5", headers=admin).status_code == 422
    added = client.post(f"/api/events/{event_id}/add-seats", json={"seats": 5}, headers=admin)
    assert added.status_code == 200
    assert added.json()["seats_available"] == 6
    assert client.post(f"/api/events/{event_id}/add-seats", json={"seats": True}, headers=admin).status_code == 422
