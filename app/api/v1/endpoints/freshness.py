from fastapi import APIRouter
from app.schemas.freshness import FreshnessScoreResponse, TriageCardResponse
router = APIRouter()
@router.post("/{batch_id}/score", 
response_model=FreshnessScoreResponse)
async def get_freshness_score(batch_id: str):
    return{"batch_id":batch_id,
           "freshness_score": 85.5,
           "estimated_shelf_life_hours": 48.0,
           "recommended_action_threshold": 70.0,
           "score_breakdown": {"temp": 0.8, "humidty": 0.9},
           "is_triage_recommended": False,
           "computed_at":"2026-04-25t12:00:00Z"
           }
@router.get("/{batch_id}/triage",
            response_model=TriageCardResponse)
async def get_triage_options(batch_id: str):
    return{
        "batch_id": batch_id,
        "current_score": 65.0,
        "decay_rate_per_hour": 1.5,
        "option": [],
        "gemini_reasoning":"Batch shows early sign of ehtylene build-up."
    }    