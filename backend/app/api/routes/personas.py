from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import db_models, schemas
from typing import List

router = APIRouter()

@router.post("", response_model=schemas.PersonaResponse)
@router.post("/", response_model=schemas.PersonaResponse)
def create_persona(persona: schemas.PersonaCreate, db: Session = Depends(get_db)):
    db_persona = db_models.Persona(**persona.model_dump())
    db.add(db_persona)
    db.commit()
    db.refresh(db_persona)
    return db_persona

@router.get("", response_model=List[schemas.PersonaResponse])
@router.get("/", response_model=List[schemas.PersonaResponse])
def list_personas(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    personas = db.query(db_models.Persona).offset(skip).limit(limit).all()
    return personas

@router.get("/{persona_id}", response_model=schemas.PersonaResponse)
def get_persona(persona_id: int, db: Session = Depends(get_db)):
    persona = db.query(db_models.Persona).filter(db_models.Persona.id == persona_id).first()
    if persona is None:
        raise HTTPException(status_code=404, detail="Persona not found")
    return persona

@router.put("/{persona_id}", response_model=schemas.PersonaResponse)
def update_persona(persona_id: int, persona_update: schemas.PersonaCreate, db: Session = Depends(get_db)):
    persona = db.query(db_models.Persona).filter(db_models.Persona.id == persona_id).first()
    if persona is None:
        raise HTTPException(status_code=404, detail="Persona not found")
        
    update_data = persona_update.model_dump()
    for key, value in update_data.items():
        setattr(persona, key, value)
        
    db.commit()
    db.refresh(persona)
    return persona

@router.delete("/{persona_id}")
def delete_persona(persona_id: int, db: Session = Depends(get_db)):
    persona = db.query(db_models.Persona).filter(db_models.Persona.id == persona_id).first()
    if persona is None:
        raise HTTPException(status_code=404, detail="Persona not found")
        
    db.delete(persona)
    db.commit()
    return {"status": "success", "message": "Persona deleted"}
