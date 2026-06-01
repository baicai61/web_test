from decimal import Decimal

from pydantic import BaseModel, Field


class CartAddRequest(BaseModel):
    course_id: int
    quantity: int = Field(1, ge=1)


class PricingRequest(BaseModel):
    course_ids: list[int]
    coupon_id: int | None = None


class PricingResult(BaseModel):
    total_amount: Decimal
    discount_amount: Decimal
    pay_amount: Decimal
    items: list[dict]
