from pydantic import BaseModel, Field
from typing import List, Literal, Optional

LanguageCode = Literal["en", "es", "pt", "ko"]
SpendingTier = Literal["free_to_play", "budget_conscious", "high_budget"]

class CitedEvidence(BaseModel):
    topic_slug: str
    title: str
    evidence_tier: Literal[
        "verified_mechanic",
        "tested_strategy",
        "emerging_hypothesis",
        "unverified_claim"
    ]
    season_tag: str
    source_reference: Optional[str] = None

class PathwayImplication(BaseModel):
    free_to_play: str
    budget_conscious: str
    high_budget: str

class StrategicAdviceResponse(BaseModel):
    language: LanguageCode
    screenshot_observations: Optional[str] = None
    recommended_action: str
    reasoning: str
    what_to_avoid: List[str]
    does_waiting_help: str
    longer_term_implications: PathwayImplication
    missing_information: List[str]
    evidence_used: List[CitedEvidence]
    confidence_note: str
