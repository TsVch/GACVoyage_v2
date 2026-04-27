from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from db.models import BookingStatus, PaymentMethod, PaymentStatus


class UserCreate(BaseModel):
    telegram_id: int
    full_name: str | None = None
    phone: str | None = None


class ExcursionCreate(BaseModel):
    title: str
    description: str
    route: str
    price: Decimal
    max_people: int = Field(gt=0)
    is_active: bool = True


class ExcursionUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    route: str | None = None
    price: Decimal | None = None
    max_people: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class BookingCreate(BaseModel):
    user_id: int
    excursion_id: int
    excursion_date: date
    persons: int = Field(gt=0)
    consent_accepted: bool
    signature_text: str | None = None
    signature_image_path: str | None = None
    status: BookingStatus = BookingStatus.pending


class BlockedDateCreate(BaseModel):
    excursion_id: int
    blocked_date: date
    reason: str
    blocked_by_admin: str


class PaymentCreate(BaseModel):
    booking_id: int
    amount: Decimal
    method: PaymentMethod = PaymentMethod.cash
    status: PaymentStatus = PaymentStatus.unpaid
    provider_ref: str | None = None


class OccupancyItem(BaseModel):
    date: date
    status: str
    seats_taken: int
    seats_left: int


class BookingOut(BaseModel):
    id: int
    user_id: int
    excursion_id: int
    excursion_date: date
    persons: int
    status: BookingStatus
    created_at: datetime

    class Config:
        from_attributes = True
