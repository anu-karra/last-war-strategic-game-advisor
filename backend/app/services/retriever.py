import math
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.core.config import settings
from app.models.domain import KnowledgeEntry, GlossaryTerm
from app.services.embeddings import embed_text

def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0

def retrieve_relevant_knowledge(
    db: Session, query: str, season_tag: str | None = None, limit: int = 4
) -> list[KnowledgeEntry]:
    query_vec = embed_text(query)
    stmt = db.query(KnowledgeEntry).filter(KnowledgeEntry.is_deprecated.is_(False))
    if season_tag and season_tag.lower() != "all":
        stmt = stmt.filter(
            or_(
                KnowledgeEntry.season_tag.ilike(f"%{season_tag}%"),
                KnowledgeEntry.season_tag == "All",
            )
        )
    if settings.is_postgres:
        return stmt.order_by(KnowledgeEntry.embedding.cosine_distance(query_vec)).limit(limit).all()

    candidates = stmt.all()
    ranked = sorted(
        candidates,
        key=lambda e: _cosine_similarity(query_vec, list(e.embedding or [])),
        reverse=True,
    )
    return ranked[:limit]

def get_glossary_map(db: Session, lang: str) -> dict[str, str]:
    terms = db.query(GlossaryTerm).all()
    return {t.en: getattr(t, lang, t.en) for t in terms}
