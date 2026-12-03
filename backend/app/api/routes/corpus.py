import uuid
import tempfile
import os
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from typing import List, Any
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.retrieval.embedder import embedder
from app.core.retrieval.vector_store import vector_store
from app.ingestion.document_loader import load_document
from app.ingestion.chunker import chunk_text
from app.db.session import get_db
from app.models import db_models

router = APIRouter()

class SearchQuery(BaseModel):
    query: str
    top_k: int = 6

@router.post("/documents")
@router.post("/documents/")
async def ingest_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    source_type = suffix.strip('.').lower()
    if source_type not in ['txt', 'md', 'pdf']:
        source_type = 'txt'

    try:
        text = load_document(tmp_path, source_type)
        chunks = chunk_text(text)

        if not chunks:
            raise HTTPException(status_code=400, detail="Document contains no extractable text or is empty.")

        # Save document record to relational DB
        doc = db_models.Document(
            title=file.filename,
            source_url_or_filename=file.filename,
            source_type=source_type
        )
        db.add(doc)
        db.flush()

        embeddings = embedder.embed_batch(chunks)
        ids = []
        metadatas = []

        for i, chunk_text_content in enumerate(chunks):
            chunk_id = f"doc_{doc.id}_chunk_{i}"
            ids.append(chunk_id)
            metadatas.append({
                "document_id": str(doc.id),
                "title": file.filename,
                "source": file.filename,
                "chunk_index": i,
            })

            chunk_record = db_models.DocumentChunk(
                document_id=doc.id,
                content=chunk_text_content,
                vector_embedding_id=chunk_id,
                chunk_index=i,
            )
            db.add(chunk_record)

        vector_store.add_chunks(ids, embeddings, chunks, metadatas)
        db.commit()

        return {"status": "success", "filename": file.filename, "chunks_indexed": len(chunks)}
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to ingest document: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@router.get("/documents")
@router.get("/documents/")
async def list_documents(db: Session = Depends(get_db)):
    docs = db.query(db_models.Document).order_by(db_models.Document.ingested_at.desc()).all()
    return [
        {
            "id": d.id,
            "title": d.title,
            "source_url_or_filename": d.source_url_or_filename,
            "source_type": d.source_type,
            "ingested_at": d.ingested_at.isoformat() if d.ingested_at else None,
        }
        for d in docs
    ]


@router.post("/search")
@router.post("/search/")
async def search_corpus(query: SearchQuery):
    query_embedding = embedder.embed(query.query)
    raw = vector_store.search(query_embedding, n_results=query.top_k)
    results = [
        {"text": r.get("document", ""), "score": 1 - (r.get("distance") or 0), "metadata": r.get("metadata", {})}
        for r in raw
    ]
    return {"results": results}
