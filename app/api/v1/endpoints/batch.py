from fastapi import APIRouter
from app.schemas.batch import BatchCreate, BatchRead, BatchStatusUpdate, SensorReadingCreate, SensorReadingRead 
router = APIRouter()
@router.post("/", 
response_model=BatchRead)
async def create_batch(data: BatchCreate):
    return{
        "id":"3fa85f64-5717-4562-b3fc-2c963f66afa6",
        "sensor_device_id": data.sensor_device_id,
        "produce_type": data.produce_type,
        "quantity_kg": data.quantity_kg,
        "freshness_score": 0.0,
        "status": "active"
    }