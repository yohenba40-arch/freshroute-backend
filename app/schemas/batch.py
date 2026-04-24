"""app/schemas/batch.py — Produce batch and sensor reading schemas."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.batch import BatchStatus, ProduceGrade


class BatchCreate(BaseModel):
    sensor_device_id: str
    produce_type: str = Field(..., example="tomato")
    quantity_kg: float = Field(..., gt=0)
    harvest_latitude: Optional[float] = None
    harvest_longitude: Optional[float] = None
    price_per_kg_listed: Optional[float] = None


class BatchRead(BaseModel):
    id: uuid.UUID
    farmer_id: uuid.UUID
    sensor_device_id: str
    produce_type: str
    quantity_kg: float
    grade: Optional[ProduceGrade]
    grade_observations: Optional[str]
    freshness_score: float
    estimated_shelf_life_hours: Optional[float]
    status: BatchStatus
    harvest_latitude: Optional[float]
    harvest_longitude: Optional[float]
    harvest_timestamp: datetime
    destination_name: Optional[str]
    price_per_kg_listed: Optional[float]
    price_per_kg_achieved: Optional[float]
    vision_scan_image_url: Optional[str]

    model_config = {"from_attributes": True}


class BatchStatusUpdate(BaseModel):
    status: BatchStatus
    destination_name: Optional[str] = None
    destination_latitude: Optional[float] = None
    destination_longitude: Optional[float] = None
    price_per_kg_achieved: Optional[float] = None


class SensorReadingCreate(BaseModel):
    batch_id: uuid.UUID
    sensor_device_id: str
    temperature_c: float = Field(..., ge=-20, le=60)
    humidity_pct: float = Field(..., ge=0, le=100)
    ethylene_ppm: float = Field(..., ge=0)
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class SensorReadingRead(BaseModel):
    id: int
    batch_id: uuid.UUID
    temperature_c: float
    humidity_pct: float
    ethylene_ppm: float
    computed_freshness_score: Optional[float]
    latitude: Optional[float]
    longitude: Optional[float]
    recorded_at: datetime

    model_config = {"from_attributes": True}