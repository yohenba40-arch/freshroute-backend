"""
app/models/user.py
──────────────────
User table — shared across all three roles (farmer, buyer, mandi).
Role determines which screens and API endpoints are accessible.

We use UUID primary keys throughout FreshRoute for two reasons:
  1. Security: sequential integer IDs leak record counts.
  2. Federation: UUIDs are safe to generate client-side (offline-first
     Flutter app can create a batch record before connectivity returns).
"""

import uuid
from enum import Enum as PyEnum

from sqlalchemy import Boolean, DateTime, Enum, Float, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class UserRole(str, PyEnum):
    FARMER = "farmer"
    BUYER = "buyer"
    MANDI = "mandi"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    phone: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False, index=True)
    preferred_language: Mapped[str] = mapped_column(String(10), default="hi")  # hi, bn, as
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    # Location (updated when app opens / GPS changes)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Timestamps
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # ── Relationships ──────────────────────────────────────────
    # A farmer has many produce batches
    batches: Mapped[list["ProduceBatch"]] = relationship(   # type: ignore[name-defined]
        "ProduceBatch", back_populates="farmer", lazy="select"
    )
    # A buyer has many orders
    orders: Mapped[list["Order"]] = relationship(           # type: ignore[name-defined]
        "Order", back_populates="buyer", lazy="select"
    )

    def __repr__(self) -> str:
        return f"<User {self.phone} [{self.role}]>"