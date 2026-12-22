import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.dependencies import get_session
from app.main import app
from examples.seed import seed


@pytest.fixture
def client():
    engine = create_engine("sqlite://", poolclass=StaticPool,
                           connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def fk(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    with Session(engine) as db:
        seed(db)
        db.commit()

    def session_override():
        with Session(engine, expire_on_commit=False) as session:
            yield session

    app.dependency_overrides[get_session] = session_override
    try:
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


create = dict(coursework_id=1, version=1, similarity=38, detailed_check=True,
              decision="revise", grade=None, due_date="2027-02-15",
              feedback="Уточнить источники в главе 2.")
replace = dict(similarity=38, detailed_check=True, decision="admit", grade=4,
               due_date=None, feedback="Цитаты проверены. Допуск обоснован.")


def test_lifecycle(client):
    res = client.post("/reviews/", json=create)
    assert res.status_code == 201
    url = f"/reviews/{res.json()['id']}"
    assert client.post("/reviews/", json=create).status_code == 409
    assert client.get(url).json() == res.json()
    assert client.get("/reviews/?coursework_id=2").json() == []
    assert "coursework" not in client.get("/reviews/").json()[0]
    assert client.get("/reviews/?with_coursework=true").json()[0]["coursework"]["threshold"] == 30
    updated = client.put(url, json=replace)
    assert updated.status_code == 200
    assert updated.json() == res.json() | replace
    assert client.put(url, json=replace).json() == updated.json()
    change = {"feedback": "Ссылки проверены, к защите допущен."}
    assert client.patch(url, json=change).json() == updated.json() | change
    assert client.get(url).json() == updated.json() | change
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.put(url, json=replace).status_code == 404


@pytest.mark.parametrize("method,body", [
    ("put", {"feedback": "Не все поля"}),
    ("put", replace | {"detailed_check": False}),
    ("put", replace | {"grade": None}),
    ("put", replace | {"version": 2}),
    ("patch", {"similarity": 101}),
    ("patch", {"feedback": None}),
    ("patch", {"grade": 5}),
    ("patch", {"decision": "admit"}),
    ("patch", {"due_date": None}),
    ("patch", {}),
])
def test_bad_update_preserves_row(client, method, body):
    before = client.post("/reviews/", json=create).json()
    url = f"/reviews/{before['id']}"
    assert client.request(method, url, json=body).status_code == 422
    assert client.get(url).json() == before


def test_versions_and_threshold(client):
    assert client.post("/reviews/", json=create | {"coursework_id": 99}).status_code == 404
    first = client.post("/reviews/", json=create).json()
    second = create | replace | {"version": 2, "similarity": 30, "detailed_check": False}
    assert client.post("/reviews/", json=second).status_code == 201
    assert len(client.get("/reviews/").json()) == 2
    assert client.get(f"/reviews/{first['id']}").json() == first

    patch = {"grade": 4, "due_date": None, "decision": "admit"}
    result = client.patch(f"/reviews/{first['id']}", json=patch)
    assert result.status_code == 200 and result.json()["due_date"] is None
