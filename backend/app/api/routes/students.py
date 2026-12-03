"""Student registration, login, assigned tests, and test submission APIs."""
from datetime import datetime, timedelta
import hashlib
import hmac
import secrets
import re

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.db_models import Assessment, AssessmentResult, Student, StudentSession

router = APIRouter()
bearer = HTTPBearer(auto_error=False)


def current_session(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)):
    session = db.get(StudentSession, hashlib.sha256(credentials.credentials.encode()).hexdigest()) if credentials else None
    if session is None or session.expires_at <= datetime.utcnow():
        raise HTTPException(401, "Please log in again.")
    return session


def require_student(student_id: int, session: StudentSession = Depends(current_session)):
    if session.student_id != student_id:
        raise HTTPException(403, "You can only access your own tests.")


def _login_payload(student, db):
    token = secrets.token_urlsafe(32)
    db.add(StudentSession(token_hash=hashlib.sha256(token.encode()).hexdigest(), student_id=student.id,
                          expires_at=datetime.utcnow() + timedelta(hours=24)))
    db.commit()
    return {**_student_payload(student), "token": token}


@router.post("/logout")
def logout(session: StudentSession = Depends(current_session), db: Session = Depends(get_db)):
    db.delete(session)
    db.commit()
    return {"message": "Logged out."}


class SignupRequest(BaseModel):
    roll_number: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    roll_number: str = Field(min_length=1, max_length=32)
    password: str = Field(min_length=1, max_length=128)


class SubmissionRequest(BaseModel):
    answers: dict[str, str] = Field(default_factory=dict)


def _hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 120_000)
    return f"{salt.hex()}${digest.hex()}"


def _check_password(password: str, stored: str | None) -> bool:
    if not stored or "$" not in stored:
        return False
    salt_hex, digest_hex = stored.split("$", 1)
    try:
        expected = _hash_password(password, bytes.fromhex(salt_hex)).split("$", 1)[1]
    except ValueError:
        return False
    return hmac.compare_digest(expected, digest_hex)


def _student_payload(student: Student) -> dict:
    return {"id": student.id, "name": student.name, "roll_number": student.roll_number, "section": student.section}


def _student_or_404(student_id: int, db: Session) -> Student:
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(404, "Student not found.")
    return student


@router.post("/signup", status_code=201)
def signup(request: SignupRequest, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.roll_number == request.roll_number.strip().upper()).first()
    if student is None:
        raise HTTPException(404, "Student roll number was not found. Use the roll number assigned by your teacher.")
    if student.name.casefold() != request.name.strip().casefold():
        raise HTTPException(422, "The name does not match the registered student record.")
    if student.password_hash:
        raise HTTPException(409, "This student account already exists. Please log in.")
    student.password_hash = _hash_password(request.password)
    db.commit()
    return _login_payload(student, db)


@router.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.roll_number == request.roll_number.strip().upper()).first()
    if student is None or not _check_password(request.password, student.password_hash):
        raise HTTPException(401, "Invalid roll number or password.")
    return _login_payload(student, db)


def _assigned_result(student_id: int, assessment_id: int, db: Session):
    result = db.query(AssessmentResult).filter_by(assessment_id=assessment_id, student_id=student_id).first()
    if result is None:
        raise HTTPException(403, "This test is not assigned to this student.")
    paper = db.get(Assessment, assessment_id)
    if paper is None:
        raise HTTPException(404, "Test not found.")
    return paper, result


def _safe_question(question: dict) -> dict:
    return {key: value for key, value in question.items() if key not in {"answer", "correct_answer", "expected_answer", "key_points", "explanation"}}


@router.get("/{student_id}/tests", dependencies=[Depends(require_student)])
def assigned_tests(student_id: int, db: Session = Depends(get_db)):
    _student_or_404(student_id, db)
    rows = db.query(AssessmentResult, Assessment).join(
        Assessment, Assessment.id == AssessmentResult.assessment_id
    ).filter(AssessmentResult.student_id == student_id).order_by(Assessment.created_at.desc()).all()
    return [{
        "id": paper.id,
        "title": paper.title,
        "total_marks": paper.total_marks,
        "submitted": result.submitted_at is not None,
        "submitted_at": result.submitted_at.isoformat() if result.submitted_at else None,
        "score": result.score,
    } for result, paper in rows]


@router.get("/{student_id}/tests/{assessment_id}", dependencies=[Depends(require_student)])
def assigned_test(student_id: int, assessment_id: int, db: Session = Depends(get_db)):
    paper, result = _assigned_result(student_id, assessment_id, db)
    return {
        "id": paper.id,
        "title": paper.title,
        "total_marks": paper.total_marks,
        "submitted": result.submitted_at is not None,
        "score": result.score,
        "questions": [_safe_question(q) for q in (paper.questions or [])],
    }


@router.post("/{student_id}/tests/{assessment_id}/submit", dependencies=[Depends(require_student)])
def submit_test(student_id: int, assessment_id: int, request: SubmissionRequest, db: Session = Depends(get_db)):
    paper, result = _assigned_result(student_id, assessment_id, db)
    if result.submitted_at is not None:
        raise HTTPException(409, "This test has already been submitted.")

    questions = paper.questions or []
    answers = {str(key): str(value).strip() for key, value in request.answers.items()}
    question_ids = {str(q.get("id", index)) for index, q in enumerate(questions)}
    if set(answers) != question_ids or any(not value for value in answers.values()):
        raise HTTPException(422, "Answer every question before submitting.")
    earned = 0.0
    auto_graded_marks = 0
    for index, question in enumerate(questions):
        question_type = str(question.get("question_type", "")).lower()
        answer = answers[str(question.get("id", index))]
        expected = str(question.get("answer", "")).strip()
        if "mcq" in question_type:
            auto_graded_marks += int(question.get("marks", 1) or 1)
            option = re.fullmatch(r"([A-D])[).]\s*(.+)", expected, re.IGNORECASE)
            accepted = {expected.casefold()} if expected else set()
            if option:
                accepted.update({option[1].casefold(), option[1].casefold() + ")", option[1].casefold() + ".", option[2].strip().casefold()})
            if answer.casefold() in accepted:
                earned += float(question.get("marks", 1) or 1)

    result.answers = answers
    result.submitted_at = datetime.utcnow()
    all_marks = sum(int(q.get("marks", 0) or 0) for q in questions)
    result.score = earned if auto_graded_marks == all_marks else None
    result.graded_at = datetime.utcnow() if result.score is not None else None
    db.commit()
    return {"message": "Test submitted successfully.", "score": result.score, "total_marks": paper.total_marks, "manual_review_required": result.score is None}
