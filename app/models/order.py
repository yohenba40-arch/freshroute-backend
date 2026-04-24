"""
app/models/order.py
───────────────────
Order       — a buyer's pre-order that locks a quantity from a batch.
DemandSignal — a buyer's standing preference used to build the live
               demand heatmap shown to farmers before they depart.

The heatmap is not built from historical averages — it is built from
live DemandSignal rows belonging to active (verified, subscribed) buyers
within the last 24 hours, weighted by their distance from the farmer.
"""

import uuid
from enum import Enum as PyEnum

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class OrderStatus(str, PyEnum):
    PENDING = "pending"         # buyer tapped pre-order
    CONFIRMED = "confirmed"     # farmer accepted
    IN_TRANSIT = "in_transit"   # batch is on the way
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PaymentMethod(str, PyEnum):
    UPI = "upi"
    CASH_ON_DELIVERY = "cod"
    WALLET = "wallet"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    batch_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("produce_batches.id"), nullable=False, index=True
    )
    buyer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )

    quantity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    price_per_kg: Mapped[float] = mapped_column(Float, nullable=False)
    total_amount: Mapped[float] = mapped_column(Float, nullable=False)
    payment_method: Mapped[PaymentMethod] = mapped_column(
        Enum(PaymentMethod), default=PaymentMethod.CASH_ON_DELIVERY
    )
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus), default=OrderStatus.PENDING, index=True
    )

    # Delivery location (buyer's address)
    delivery_latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    delivery_longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    delivery_address: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Pooling — multiple orders on same delivery run
    pool_group_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # ── Relationships ──────────────────────────────────────────
    batch: Mapped["ProduceBatch"] = relationship("ProduceBatch", back_populates="orders")  # type: ignore
    buyer: Mapped["User"] = relationship("User", back_populates="orders")  # type: ignore


class DemandSignal(Base):
    """
    Buyers broadcast what they want before a farmer departs.
    These rows feed the heatmap overlay in the farmer app.

    A signal expires after 24 hours (pruned by Celery).
    When a buyer places an actual Order, the DemandSignal is
    fulfilled and marked inactive.
    """
    __tablename__ = "demand_signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    buyer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    produce_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    quantity_kg_wanted: Mapped[float] = mapped_column(Float, nullable=False)
    max_price_per_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    min_freshness_score: Mapped[float] = mapped_column(Float, default=60.0)

    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    is_active: Mapped[bool] = mapped_column(default=True, index=True)
    expires_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )