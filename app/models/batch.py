"""
app/models/batch.py
───────────────────
ProduceBatch  — one crate / load the farmer is carrying.
SensorReading — time-series readings written every 5 minutes by
                the MQTT ingestion pipeline. We keep the last
                48 hours of readings per batch for the Gemini
                freshness trend analysis.

Design note: We intentionally keep sensor readings in Postgres
rather than a pure time-series DB (like InfluxDB) to avoid
operational complexity for an MVP. Readings older than 48 hours
are purged by a nightly Celery task.
"""

import uuid
from enum import Enum as PyEnum

from sqlalchemy import (
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ProduceGrade(str, PyEnum):
    A = "A"   # retail quality
    B = "B"   # restaurant / hospitality
    C = "C"   # processing / factory


class BatchStatus(str, PyEnum):
    HARVESTED = "harvested"         # sensor attached, not yet moving
    EN_ROUTE = "en_route"           # farmer is driving
    TRIAGE = "triage"               # score below threshold
    DELIVERED = "delivered"         # arrived at destination
    PARTIALLY_SOLD = "partially_sold"
    DONATED = "donated"
    WASTED = "wasted"


class ProduceBatch(Base):
    __tablename__ = "produce_batches"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    farmer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    sensor_device_id: Mapped[str] = mapped_column(
        String(64), nullable=False, index=True
    )

    # Produce metadata
    produce_type: Mapped[str] = mapped_column(String(100), nullable=False)  # "tomato"
    quantity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    grade: Mapped[ProduceGrade | None] = mapped_column(
        Enum(ProduceGrade), nullable=True
    )
    grade_observations: Mapped[str | None] = mapped_column(Text, nullable=True)
    vision_scan_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Freshness (latest computed values — updated every 5 min)
    freshness_score: Mapped[float] = mapped_column(Float, default=100.0)
    estimated_shelf_life_hours: Mapped[float | None] = mapped_column(Float, nullable=True)
    triage_threshold: Mapped[float] = mapped_column(Float, default=45.0)

    # Location at harvest
    harvest_latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    harvest_longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    harvest_timestamp: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # Destination (set after route selection)
    destination_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    destination_latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    destination_longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Status
    status: Mapped[BatchStatus] = mapped_column(
        Enum(BatchStatus), default=BatchStatus.HARVESTED, index=True
    )

    # Price
    price_per_kg_listed: Mapped[float | None] = mapped_column(Float, nullable=True)
    price_per_kg_achieved: Mapped[float | None] = mapped_column(Float, nullable=True)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # ── Relationships ──────────────────────────────────────────
    farmer: Mapped["User"] = relationship("User", back_populates="batches")  # type: ignore
    sensor_readings: Mapped[list["SensorReading"]] = relationship(
        "SensorReading", back_populates="batch", lazy="select",
        cascade="all, delete-orphan"
    )
    orders: Mapped[list["Order"]] = relationship(  # type: ignore
        "Order", back_populates="batch", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<Batch {self.produce_type} {self.freshness_score:.0f}% [{self.status}]>"


class SensorReading(Base):
    """
    Raw time-series readings from the IoT sensor pack.
    One row per 5-minute interval per batch.

    Columns mirror the hardware:
      temperature_c  — from DHT22 / SHT31
      humidity_pct   — from DHT22 / SHT31
      ethylene_ppm   — from MiCS-5524 / CCS811
      latitude/longitude — GPS from the farmer's phone
    """
    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    batch_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("produce_batches.id"), nullable=False, index=True
    )
    sensor_device_id: Mapped[str] = mapped_column(String(64), nullable=False)

    # Sensor values
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    humidity_pct: Mapped[float] = mapped_column(Float, nullable=False)
    ethylene_ppm: Mapped[float] = mapped_column(Float, nullable=False)

    # Location at time of reading
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Freshness score calculated from this reading
    computed_freshness_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    recorded_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), index=True
    )

    batch: Mapped["ProduceBatch"] = relationship(
        "ProduceBatch", back_populates="sensor_readings"
    )