from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import sessionmaker
from app.models.user import User
from app.core.security import hash_password


def token(client,email,password="password-12345"):
    response=client.post("/api/auth/login",json={"email":email,"password":password})
    assert response.status_code==200
    return {"Authorization":f"Bearer {response.json()['access_token']}"}


def admin_token(db_engine,client):
    with sessionmaker(bind=db_engine)() as db:
        db.add(User(email="integrity-admin@example.com",password_hash=hash_password("admin-password-123"),role="admin"))
        db.commit()
    return token(client,"integrity-admin@example.com","admin-password-123")


def make_event(client,headers,code,when,price="450.00"):
    response=client.post("/api/events",headers=headers,json={
        "code":code,"name":code,"venue":"Auditorium","category":"concert",
        "starts_at":when.isoformat(),"ticket_price":price,"seats_available":5
    })
    assert response.status_code==201
    return response.json()


def test_booking_price_snapshot_private_booking_list_and_event_history(db_engine,client):
    client.post("/api/auth/register",json={"email":"ticket-owner@example.com","password":"password-12345"})
    client.post("/api/auth/register",json={"email":"other-ticket-user@example.com","password":"password-12345"})
    owner=token(client,"ticket-owner@example.com")
    other=token(client,"other-ticket-user@example.com")
    admin=admin_token(db_engine,client)
    event=make_event(client,admin,"PRICE-SNAPSHOT",datetime.now(timezone.utc)+timedelta(days=8))
    booking=client.post(f"/api/bookings/{event['id']}/book",headers=owner,json={"tickets":2}).json()

    assert client.get("/api/bookings/me",headers=owner).json()[0]["id"]==booking["id"]
    assert client.get("/api/bookings/me",headers=other).json()==[]
    changed=client.put(f"/api/events/{event['id']}",headers=admin,json={"ticket_price":"999.00"})
    assert changed.status_code==200
    persisted=client.get("/api/bookings/me",headers=owner).json()[0]
    assert persisted["unit_price"]=="450.00"
    assert persisted["total_price"]=="900.00"
    assert client.delete(f"/api/events/{event['id']}",headers=admin).status_code==409

    assert client.post(f"/api/bookings/{booking['id']}/cancel",headers=owner).status_code==200
    # Even cancelled bookings remain as history and therefore retain the event FK.
    assert client.delete(f"/api/events/{event['id']}",headers=admin).status_code==409


def test_event_search_inclusive_utc_date_range(db_engine,client):
    client.post("/api/auth/register",json={"email":"date-search@example.com","password":"password-12345"})
    user=token(client,"date-search@example.com")
    admin=admin_token(db_engine,client)
    today=datetime.now(timezone.utc).date()
    first=make_event(client,admin,"DATE-IN",datetime.combine(today+timedelta(days=3),datetime.min.time(),tzinfo=timezone.utc))
    make_event(client,admin,"DATE-OUT",datetime.combine(today+timedelta(days=10),datetime.min.time(),tzinfo=timezone.utc))
    response=client.get("/api/events/search",headers=user,params={
        "date_from":str(today+timedelta(days=2)),"date_to":str(today+timedelta(days=4))
    })
    assert response.status_code==200
    assert [event["id"] for event in response.json()]==[first["id"]]
