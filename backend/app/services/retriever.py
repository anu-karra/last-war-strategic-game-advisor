from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.domain import KnowledgeEntry, GlossaryTerm
from app.services.embeddings import embed_text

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
    return stmt.order_by(KnowledgeEntry.embedding.cosine_distance(query_vec)).limit(limit).all()

def get_glossary_map(db: Session, lang: str) -> dict[str, str]:
    terms = db.query(GlossaryTerm).all()
    return {t.en: getattr(t, lang, t.en) for t in terms}
