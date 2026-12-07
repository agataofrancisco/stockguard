"""Schemas Pydantic para pedidos."""

from __future__ import annotations

from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


class OrderCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class OrderOut(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: str
    total_price: str
    status: str
    created_at: str

    model_config = ConfigDict(from_attributes=True)


class PurchaseResult(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    remaining_stock: int
    status: str
