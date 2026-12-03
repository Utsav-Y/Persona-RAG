"""Student authentication, submissions, and teacher review regressions."""
from datetime import datetime, timedelta
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.api.routes import students, assessments
from app.core.assessment.seed import seed_assessment_data
from app.db.session import Base, get_db
from app.models.db_models import StudentSession


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        seed_assessment_data(db)
    app = FastAPI()
    app.include_router(students.router, prefix="/students")
    app.include_router(assessments.router, prefix="/assessments")
    def database():
        with Session(engine) as db:
            yield db
    app.dependency_overrides[get_db] = database
    with TestClient(app) as client:
        client.test_engine = engine
        yield client
    engine.dispose()


def register(client):
    student = client.get("/assessments/students").json()[0]
    data = {"roll_number": student["roll_number"], "name": student["name"], "password": "test-password"}
    response = client.post("/students/signup", json=data)
    assert response.status_code == 201
    client.headers["Authorization"] = "Bearer " + response.json()["token"]
    return data


def assign(client, question_ids):
    response = client.post("/assessments", json={"title": "Regression", "question_ids": question_ids, "student_ids": [1]})
    assert response.status_code == 201
    return f'/students/1/tests/{response.json()["id"]}'


def test_login_access_and_logout(client):
    assert client.get("/students/1/tests").status_code == 401
    data = register(client)
    assert client.get("/students/1/tests").status_code == 200
    assert client.get("/students/2/tests").status_code == 403
    assert client.post("/students/signup", json=data).status_code == 409
    assert client.post("/students/login", json={**data, "password": "wrong"}).status_code == 401
    assert client.post("/students/logout").status_code == 200
    assert client.get("/students/1/tests").status_code == 401
    assert client.post("/students/login", json=data).status_code == 200


def test_expired_session(client):
    register(client)
    with Session(client.test_engine) as db:
        session = db.query(StudentSession).one()
        session.expires_at = datetime.utcnow() - timedelta(seconds=1)
        db.commit()
    assert client.get("/students/1/tests").status_code == 401


@pytest.mark.parametrize("answer,score", [("C", 1), ("C) tuple", 1), ("tuple", 1), ("Cats", 0), ("A", 0)])
def test_mcq_grading_and_duplicate_submission(client, answer, score):
    register(client)
    path = assign(client, [1])
    paper = client.get(path).json()
    assert "answer" not in paper["questions"][0]
    assert client.get(path.replace("/1/tests", "/2/tests")).status_code == 403
    assert client.post(path + "/submit", json={"answers": {}}).status_code == 422
    response = client.post(path + "/submit", json={"answers": {"1": answer}})
    assert response.status_code == 200
    assert response.json()["score"] == score
    assert client.post(path + "/submit", json={"answers": {"1": answer}}).status_code == 409


def test_written_answers_available_for_teacher_review(client):
    register(client)
    path = assign(client, [1, 2])
    answers = {"1": "C", "2": "Lists are mutable; tuples are immutable."}
    response = client.post(path + "/submit", json={"answers": answers})
    assert response.json()["manual_review_required"] is True
    assessment_id = path.split("/")[-1]
    detail = client.get(f"/assessments/{assessment_id}").json()
    assert detail["students"][0]["answers"] == answers
    assert detail["students"][0]["submitted"] is True
    assert client.put(f"/assessments/{assessment_id}/scores/1", json={"score": 4}).status_code == 200
    assert client.get(path).json()["score"] == 4
