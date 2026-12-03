from sqlalchemy import Column, Integer, String, Float, Text, JSON, DateTime, ForeignKey, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.session import Base

class Persona(Base):
    __tablename__ = "personas"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    expertise_level = Column(String) # "beginner" | "intermediate" | "expert"
    tone = Column(String) # "formal" | "casual" | "technical" | "conversational" | "persuasive"
    reading_level = Column(Integer)
    interests = Column(JSON)
    preferred_platforms = Column(JSON)
    vocabulary_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    requests = relationship("GenerationRequest", back_populates="persona")

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    source_url_or_filename = Column(String)
    source_type = Column(String)
    ingested_at = Column(DateTime, default=datetime.utcnow)

    chunks = relationship("DocumentChunk", back_populates="document")
    citations = relationship("Citation", back_populates="document")

class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    content = Column(Text)
    vector_embedding_id = Column(String, index=True)  # ID used in the vector store (Qdrant)
    chunk_index = Column(Integer)

    document = relationship("Document", back_populates="chunks")
    claims_supported = relationship("Claim", back_populates="supporting_chunk")

class GenerationRequest(Base):
    __tablename__ = "generation_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String)
    persona_id = Column(Integer, ForeignKey("personas.id"))
    platforms = Column(JSON)
    status = Column(String) # "pending", "processing", "completed", "failed"
    created_at = Column(DateTime, default=datetime.utcnow)

    persona = relationship("Persona", back_populates="requests")
    generated_contents = relationship("GeneratedContent", back_populates="request")

class GeneratedContent(Base):
    __tablename__ = "generated_content"
    
    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("generation_requests.id"))
    platform = Column(String)
    draft_text = Column(Text)
    final_text = Column(Text)
    quality_score = Column(Float, nullable=True)
    hallucination_rate = Column(Float, nullable=True)
    citation_coverage = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    request = relationship("GenerationRequest", back_populates="generated_contents")
    claims = relationship("Claim", back_populates="content")
    citations = relationship("Citation", back_populates="content")

class Claim(Base):
    __tablename__ = "claims"
    
    id = Column(Integer, primary_key=True, index=True)
    content_id = Column(Integer, ForeignKey("generated_content.id"))
    claim_text = Column(Text)
    verification_status = Column(String) # "supported", "contradicted", "not_found"
    confidence_score = Column(Float)
    supporting_chunk_id = Column(Integer, ForeignKey("document_chunks.id"), nullable=True)

    content = relationship("GeneratedContent", back_populates="claims")
    supporting_chunk = relationship("DocumentChunk", back_populates="claims_supported")
    citations = relationship("Citation", back_populates="claim")

class Citation(Base):
    __tablename__ = "citations"
    
    id = Column(Integer, primary_key=True, index=True)
    content_id = Column(Integer, ForeignKey("generated_content.id"))
    claim_id = Column(Integer, ForeignKey("claims.id"))
    document_id = Column(Integer, ForeignKey("documents.id"))
    citation_marker = Column(String) # e.g., "[1]"
    snippet = Column(Text)

    content = relationship("GeneratedContent", back_populates="citations")
    claim = relationship("Claim", back_populates="citations")
    document = relationship("Document", back_populates="citations")

class QuestionPaper(Base):
    __tablename__ = "question_papers"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String, index=True)
    difficulty = Column(String)  # "easy" | "medium" | "hard" | "mixed"
    paper_data = Column(JSON)    # Full paper structure with all questions + answers
    total_marks = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    roll_number = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    section = Column(String, nullable=False, index=True)
    password_hash = Column(String, nullable=True)


class StudentSession(Base):
    __tablename__ = "student_sessions"
    token_hash = Column(String, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    expires_at = Column(DateTime, nullable=False)


class BankQuestion(Base):
    __tablename__ = "bank_questions"
    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True, nullable=False)
    subject = Column(String, nullable=False)
    question_type = Column(String, nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    marks = Column(Integer, nullable=False)
    rbt_level = Column(String, nullable=False)


class Assessment(Base):
    __tablename__ = "assessments"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    questions = Column(JSON, nullable=False)
    total_marks = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class AssessmentResult(Base):
    __tablename__ = "assessment_results"
    __table_args__ = (UniqueConstraint('assessment_id', 'student_id'),)
    id = Column(Integer, primary_key=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    score = Column(Float, nullable=True)
    graded_at = Column(DateTime, nullable=True)
    answers = Column(JSON, nullable=True)
    submitted_at = Column(DateTime, nullable=True)
