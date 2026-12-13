from datetime import datetime, timedelta, timezone
from sqlalchemy import update
from sqlalchemy.orm import sessionmaker
from app.models.event import Event
from app.models.user import User
from app.models.booking import Booking
from app.core.security import hash_password
from app.services.booking_service import BookingService

def test_cannot_cancel_after_event_has_started(db_engine, client):
    factory=sessionmaker(bind=db_engine,autoflush=False,expire_on_commit=False)
    client.post("/api/auth/register",json={"email":"late-cancel@example.com","password":"password-12345"})
    login=client.post("/api/auth/login",json={"email":"late-cancel@example.com","password":"password-12345"}).json()
    headers={"Authorization":f"Bearer {login['access_token']}"}
    with factory() as db:
        admin=User(email="late-admin@example.com",password_hash=hash_password("admin-password-123"),role="admin")
        db.add(admin);db.commit()
    admin_login=client.post("/api/auth/login",json={"email":"late-admin@example.com","password":"admin-password-123"}).json()
    admin_headers={"Authorization":f"Bearer {admin_login['access_token']}"}
    starts=datetime.now(timezone.utc)+timedelta(days=2)
    created=client.post("/api/events",headers=admin_headers,json={"code":"LATE-CANCEL","name":"Late Cancel Test","venue":"Hall","category":"concert","starts_at":starts.isoformat(),"ticket_price":"100.00","seats_available":4})
    event_id=created.json()["id"]
    booking=client.post(f"/api/bookings/{event_id}/book",headers=headers,json={"tickets":2}).json()
    with factory() as db:
        db.execute(update(Event).where(Event.id==event_id).values(starts_at=datetime.now(timezone.utc)-timedelta(minutes=1)))
        db.commit()
    response=client.post(f"/api/bookings/{booking['id']}/cancel",headers=headers)
    assert response.status_code==409
    with factory() as db:
        assert db.get(Booking,booking["id"]).status=="confirmed"
        assert db.get(Event,event_id).seats_available==2

def test_duplicate_code_on_event_update_is_conflict(db_engine,client):
    from datetime import datetime,timedelta,timezone
    client.post("/api/auth/register",json={"email":"editor@example.com","password":"password-12345"})
    with sessionmaker(bind=db_engine)() as db:
        db.add(User(email="event-admin@example.com",password_hash=hash_password("admin-password-123"),role="admin"));db.commit()
    token=client.post("/api/auth/login",json={"email":"event-admin@example.com","password":"admin-password-123"}).json()["access_token"]
    headers={"Authorization":f"Bearer {token}"}
    def make(code):
        return client.post("/api/events",headers=headers,json={"code":code,"name":code,"venue":"Hall","category":"concert","starts_at":(datetime.now(timezone.utc)+timedelta(days=3)).isoformat(),"ticket_price":"100.00","seats_available":4}).json()["id"]
    first,second=make("CODE-A"),make("CODE-B")
    assert client.put(f"/api/events/{second}",headers=headers,json={"code":"CODE-A"}).status_code==409
