"""app/schemas/freshness.py — Freshness and triage response shapes."""

import uuid
from typing import List, Optional

from pydantic import BaseModel, Field


class FreshnessScoreResponse(BaseModel):
    batch_id: uuid.UUID
    freshness_score: float = Field(..., ge=0, le=100)
    estimated_shelf_life_hours: float
    recommended_action_threshold: float
    score_breakdown: dict            # e.g. {"ethylene": 0.4, "temp": 0.3, ...}
    is_triage_recommended: bool
    computed_at: str                 # ISO timestamp


class TriageOption(BaseModel):
    option_number: int               # 1, 2, or 3
    action: str                      # "reroute" | "flash_discount" | "donate"
    description: str
    destination_name: Optional[str]
    destination_latitude: Optional[float]
    destination_longitude: Optional[float]
    expected_revenue_inr: Optional[float]
    confidence_score: float          # 0–1
    time_window_minutes: int         # how long this option remains valid


class TriageCardResponse(BaseModel):
    batch_id: uuid.UUID
    current_score: float
    decay_rate_per_hour: float
    options: List[TriageOption]
    gemini_reasoning: str            # summary of why Gemini ranked options this way