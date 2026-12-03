from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.api.routes.assessments import router
from app.core.assessment.seed import seed_assessment_data
from app.db.session import Base, get_db


@pytest.fixture
def client():
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        seed_assessment_data(db)
        seed_assessment_data(db)
    app = FastAPI()
    app.include_router(router, prefix='/assessments')
    def session():
        with Session(engine) as db:
            yield db
    app.dependency_overrides[get_db] = session
    with TestClient(app) as client:
        yield client
    engine.dispose()


def create(client, **kwargs):
    return client.post('/assessments', json={'title': 'Test', 'question_ids': [3], **kwargs})


def test_seed_is_idempotent(client):
    students = client.get('/assessments/students').json()
    assert len(students) == 180
    assert len({s['roll_number'] for s in students}) == 180
    assert len({s['name'] for s in students}) == 180
    assert all(sum(s['section'] == section for s in students) == 60 for section in ['ITA', 'ITB', 'ITC'])
    assert len(client.get('/assessments/questions').json()) == 18


@pytest.mark.parametrize('targets,count', [({'student_ids': [1, 2]}, 2), ({'sections': ['ITB']}, 60), ({'all_students': True}, 180), ({'sections': ['ITA'], 'student_ids': [1, 61]}, 61)])
def test_assignment_targets(client, targets, count):
    response = create(client, **targets)
    assert response.status_code == 201
    result = client.get(f"/assessments/{response.json()['id']}").json()
    assert len(result['students']) == count
    assert result['metrics']['pending'] == count
    assert result['metrics']['failed'] == 0
    assert result['metrics']['average_percentage'] is None
    assert result['questions'][0]['answer']


def test_scores_thresholds_and_pending_exclusion(client):
    paper = create(client, student_ids=[1, 2, 61, 121]).json()
    path = f"/assessments/{paper['id']}"
    # Maximum 5: exactly 40% passes, a zero is graded and fails.
    for student, score in [(1, 2), (2, 0), (61, 5)]:
        assert client.put(f'{path}/scores/{student}', json={'score': score}).status_code == 200
    result = client.get(path).json()
    m = result['metrics']
    assert (m['graded'], m['pending'], m['passed'], m['failed']) == (3, 1, 2, 1)
    assert m['average_percentage'] == 46.67
    assert m['median_percentage'] == 40
    assert m['pass_rate'] == 66.67
    assert result['sections']['ITA']['failed'] == 1
    assert result['sections']['ITC']['average_percentage'] is None
    assert client.put(f'{path}/scores/1', json={'score': None}).status_code == 200
    assert client.get(path).json()['metrics']['pending'] == 2


def test_invalid_targets_and_scores(client):
    assert create(client).status_code == 422
    assert create(client, sections=['ITD']).status_code == 422
    assert create(client, student_ids=[9999]).status_code == 404
    assert client.post('/assessments', json={'title': 'Bad', 'question_ids': [9999], 'all_students': True}).status_code == 404
    paper = create(client, student_ids=[1]).json()
    path = f"/assessments/{paper['id']}/scores"
    for invalid in [-1, 5.01, 'NaN', 'Infinity']:
        assert client.put(f'{path}/1', json={'score': invalid}).status_code == 422
    assert client.put(f'{path}/2', json={'score': 1}).status_code == 404
    assert client.get('/assessments/9999').status_code == 404
