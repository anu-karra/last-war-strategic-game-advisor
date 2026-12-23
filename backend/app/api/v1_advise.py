import uuid
from pathlib import Path
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.models.domain import AdviceAuditLog
from app.schemas.advice import LanguageCode, SpendingTier, StrategicAdviceResponse
from app.services.retriever import retrieve_relevant_knowledge, get_glossary_map
from app.services.decision_engine import generate_strategic_advice

router = APIRouter(prefix="/api/v1", tags=["Advisor"])

ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB

@router.post("/advise", response_model=StrategicAdviceResponse)
async def get_strategic_advice(
    question: str = Form(..., min_length=3, max_length=2000),
    language: LanguageCode = Form("en"),
    spending_tier: SpendingTier = Form("free_to_play"),
    season_tag: str = Form("All"),
    screenshot: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    image_bytes = None
    image_mime = "image/png"
    saved_path = None
    expires_at = None

    if screenshot and screenshot.filename:
        if screenshot.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(status_code=400, detail="Only PNG, JPEG, or WEBP screenshots are supported.")
        image_bytes = await screenshot.read()
        if len(image_bytes) > MAX_IMAGE_BYTES:
            raise HTTPException(status_code=400, detail="Screenshot must be under 5 MB.")
        image_mime = screenshot.content_type
        ext = Path(screenshot.filename).suffix or ".png"
        file_name = f"{uuid.uuid4()}{ext}"
        dest = Path(settings.upload_dir) / file_name
        dest.write_bytes(image_bytes)
        saved_path = str(dest)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=settings.screenshot_retention_hours)

    entries = retrieve_relevant_knowledge(db, query=question, season_tag=season_tag)
    glossary = get_glossary_map(db, lang=language)

    advice = generate_strategic_advice(
        question=question,
        language=language,
        spending_tier=spending_tier,
        season_tag=season_tag,
        retrieved_entries=entries,
        glossary_map=glossary,
        image_bytes=image_bytes,
        image_mime=image_mime,
    )

    log = AdviceAuditLog(
        language=language,
        spending_tier=spending_tier,
        season_tag=season_tag,
        user_question=question,
        screenshot_path=saved_path,
        screenshot_expires_at=expires_at,
        structured_response=advice.model_dump(),
        flagged_for_review=(len(entries) == 0),
    )
    db.add(log)
    db.commit()
    return advice
