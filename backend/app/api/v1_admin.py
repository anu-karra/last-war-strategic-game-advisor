from uuid import UUID
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.models.domain import KnowledgeEntry, GlossaryTerm, EvidenceTier, AdviceAuditLog
from app.services.embeddings import embed_text

router = APIRouter(prefix="/api/v1/admin", tags=["Admin"])

def verify_admin(x_admin_token: str = Header(...)):
    if x_admin_token != settings.jwt_secret:
        raise HTTPException(status_code=401, detail="Invalid admin token")

class KnowledgeCreate(BaseModel):
    topic_slug: str
    title: str
    content: str
    evidence_tier: EvidenceTier = EvidenceTier.TESTED_STRATEGY
    season_tag: str = "All"
    game_version: str = "1.0"
    source_reference: str | None = None

class GlossaryCreate(BaseModel):
    term_key: str
    category: str
    en: str
    es: str
    pt: str
    ko: str

@router.get("/knowledge")
def list_knowledge(db: Session = Depends(get_db)):
    rows = db.query(KnowledgeEntry).order_by(KnowledgeEntry.created_at.desc()).all()
    return [
        {
            "id": str(r.id),
            "topic_slug": r.topic_slug,
            "title": r.title,
            "content": r.content,
            "evidence_tier": r.evidence_tier.value,
            "season_tag": r.season_tag,
            "game_version": r.game_version,
            "source_reference": r.source_reference,
            "is_deprecated": r.is_deprecated,
        }
        for r in rows
    ]

@router.post("/knowledge", dependencies=[Depends(verify_admin)])
def create_knowledge(payload: KnowledgeCreate, db: Session = Depends(get_db)):
    vec = embed_text(f"{payload.title}\n{payload.content}")
    entry = KnowledgeEntry(**payload.model_dump(), embedding=vec)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {"id": str(entry.id), "topic_slug": entry.topic_slug, "status": "created"}

@router.patch("/knowledge/{entry_id}/deprecate", dependencies=[Depends(verify_admin)])
def deprecate_knowledge(entry_id: UUID, db: Session = Depends(get_db)):
    entry = db.query(KnowledgeEntry).filter(KnowledgeEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    entry.is_deprecated = True
    db.commit()
    return {"id": str(entry.id), "is_deprecated": True}

@router.get("/glossary")
def list_glossary(db: Session = Depends(get_db)):
    return db.query(GlossaryTerm).all()

@router.post("/glossary", dependencies=[Depends(verify_admin)])
def create_glossary(payload: GlossaryCreate, db: Session = Depends(get_db)):
    term = GlossaryTerm(**payload.model_dump())
    db.add(term)
    db.commit()
    db.refresh(term)
    return term

@router.get("/audit-logs", dependencies=[Depends(verify_admin)])
def list_audit_logs(db: Session = Depends(get_db)):
    return db.query(AdviceAuditLog).order_by(AdviceAuditLog.created_at.desc()).limit(25).all()
