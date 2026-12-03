"""Local admin assessment workflow. Ungraded students never count as failures."""
from datetime import datetime
from statistics import mean, median
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.db_models import Student, BankQuestion, Assessment, AssessmentResult
from app.core.assessment.seed import SECTIONS

router = APIRouter()


class AssignmentRequest(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    question_ids: list[int] = Field(min_length=1, max_length=100)
    student_ids: list[int] = Field(default_factory=list)
    sections: list[Literal['ITA', 'ITB', 'ITC']] = Field(default_factory=list)
    all_students: bool = False


class ScoreRequest(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    score: float | None = Field(default=None, ge=0)


def question_dict(q):
    return {key: getattr(q, key) for key in ['id', 'subject', 'question_type', 'question', 'answer', 'marks', 'rbt_level']}


@router.get('/students')
def students(db: Session = Depends(get_db)):
    return [{key: getattr(s, key) for key in ['id', 'roll_number', 'name', 'section']}
            for s in db.query(Student).order_by(Student.roll_number).all()]


@router.get('/questions')
def questions(db: Session = Depends(get_db)):
    return [question_dict(q) for q in db.query(BankQuestion).order_by(BankQuestion.id).all()]


@router.post('', status_code=201)
def assign(request: AssignmentRequest, db: Session = Depends(get_db)):
    if not request.title.strip():
        raise HTTPException(422, 'Enter an assessment title.')
    selected_questions = db.query(BankQuestion).filter(BankQuestion.id.in_(set(request.question_ids))).all()
    if len(selected_questions) != len(set(request.question_ids)):
        raise HTTPException(404, 'One or more selected questions do not exist.')
    if request.student_ids:
        count = db.query(Student).filter(Student.id.in_(set(request.student_ids))).count()
        if count != len(set(request.student_ids)):
            raise HTTPException(404, 'One or more selected students do not exist.')
    recipients = db.query(Student)
    if not request.all_students:
        if not request.sections and not request.student_ids:
            raise HTTPException(422, 'Select at least one student or section.')
        recipients = recipients.filter(or_(Student.id.in_(request.student_ids), Student.section.in_(request.sections)))
    recipients = recipients.all()
    if not recipients:
        raise HTTPException(422, 'No students match the selection.')
    # Store a snapshot so future bank edits cannot change assigned papers or marks.
    paper = Assessment(title=request.title.strip(), questions=[question_dict(q) for q in selected_questions],
                       total_marks=sum(q.marks for q in selected_questions))
    db.add(paper)
    db.flush()
    db.add_all([AssessmentResult(assessment_id=paper.id, student_id=s.id) for s in recipients])
    db.commit()
    return {'id': paper.id, 'title': paper.title, 'assigned': len(recipients), 'total_marks': paper.total_marks}


def metrics(rows, total_marks):
    scores = [r['score'] for r in rows if r['score'] is not None]
    percentages = [s / total_marks * 100 for s in scores]
    passed = sum(s * 100 >= total_marks * 40 for s in scores)
    return {
        'assigned': len(rows), 'graded': len(scores), 'pending': len(rows) - len(scores),
        'passed': passed, 'failed': len(scores) - passed,
        'pass_rate': round(passed / len(scores) * 100, 2) if scores else None,
        'average_score': round(mean(scores), 2) if scores else None,
        'average_percentage': round(mean(percentages), 2) if scores else None,
        'median_percentage': round(median(percentages), 2) if scores else None,
        'highest_percentage': round(max(percentages), 2) if scores else None,
        'lowest_percentage': round(min(percentages), 2) if scores else None,
    }


@router.get('')
def list_assessments(db: Session = Depends(get_db)):
    return [{'id': p.id, 'title': p.title, 'total_marks': p.total_marks, 'created_at': p.created_at.isoformat()}
            for p in db.query(Assessment).order_by(Assessment.created_at.desc(), Assessment.id.desc()).all()]


@router.get('/{assessment_id}')
def detail(assessment_id: int, db: Session = Depends(get_db)):
    paper = db.get(Assessment, assessment_id)
    if paper is None:
        raise HTTPException(404, 'Assessment not found.')
    results = db.query(AssessmentResult, Student).join(Student, Student.id == AssessmentResult.student_id).filter(
        AssessmentResult.assessment_id == assessment_id).order_by(Student.roll_number).all()
    rows = []
    for result, student in results:
        pct = result.score / paper.total_marks * 100 if result.score is not None else None
        rows.append({'student_id': student.id, 'name': student.name, 'roll_number': student.roll_number,
                     'section': student.section, 'score': result.score, 'submitted': result.submitted_at is not None,
                     'submitted_at': result.submitted_at.isoformat() if result.submitted_at else None,
                     'answers': result.answers or {}, 'percentage': round(pct, 2) if pct is not None else None,
                     'status': 'Pending' if pct is None else ('Pass' if result.score * 100 >= paper.total_marks * 40 else 'Fail')})
    return {'id': paper.id, 'title': paper.title, 'questions': paper.questions, 'total_marks': paper.total_marks,
            'students': rows, 'metrics': metrics(rows, paper.total_marks),
            'sections': {s: metrics([r for r in rows if r['section'] == s], paper.total_marks) for s in SECTIONS}}


@router.put('/{assessment_id}/scores/{student_id}')
def save_score(assessment_id: int, student_id: int, request: ScoreRequest, db: Session = Depends(get_db)):
    paper = db.get(Assessment, assessment_id)
    if paper is None:
        raise HTTPException(404, 'Assessment not found.')
    result = db.query(AssessmentResult).filter_by(assessment_id=assessment_id, student_id=student_id).first()
    if result is None:
        raise HTTPException(404, 'This student is not assigned to the assessment.')
    if request.score is not None and request.score > paper.total_marks:
        raise HTTPException(422, f'Score cannot exceed {paper.total_marks}.')
    result.score = request.score
    result.graded_at = datetime.utcnow() if request.score is not None else None
    db.commit()
    return {'student_id': student_id, 'score': result.score}
