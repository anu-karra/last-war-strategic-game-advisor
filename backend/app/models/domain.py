import enum
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Boolean, DateTime, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
from app.db.session import Base

class EvidenceTier(str, enum.Enum):
    VERIFIED_MECHANIC = "verified_mechanic"
    TESTED_STRATEGY = "tested_strategy"
    EMERGING_HYPOTHESIS = "emerging_hypothesis"
    UNVERIFIED_CLAIM = "unverified_claim"

class KnowledgeEntry(Base):
    __tablename__ = "knowledge_entries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic_slug = Column(String(120), index=True, nullable=False)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    evidence_tier = Column(Enum(EvidenceTier), nullable=False, default=EvidenceTier.TESTED_STRATEGY)
    season_tag = Column(String(64), index=True, default="All")
    game_version = Column(String(64), default="1.0")
    source_reference = Column(String(255), nullable=True)
    is_deprecated = Column(Boolean, default=False, index=True)
    embedding = Column(Vector(384), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class GlossaryTerm(Base):
    __tablename__ = "glossary_terms"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    term_key = Column(String(120), unique=True, index=True, nullable=False)
    category = Column(String(64), index=True, nullable=False)
    en = Column(String(255), nullable=False)
    es = Column(String(255), nullable=False)
    pt = Column(String(255), nullable=False)
    ko = Column(String(255), nullable=False)

class AdviceAuditLog(Base):
    __tablename__ = "advice_audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    language = Column(String(8), nullable=False)
    spending_tier = Column(String(32), nullable=False)
    season_tag = Column(String(64), nullable=True)
    user_question = Column(Text, nullable=False)
    screenshot_path = Column(String(512), nullable=True)
    screenshot_expires_at = Column(DateTime(timezone=True), nullable=True)
    structured_response = Column(JSON, nullable=False)
    flagged_for_review = Column(Boolean, default=False)
    admin_correction_note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
