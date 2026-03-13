from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ToolResult(BaseModel):
    status: Literal["success", "error"]
    message: str
    data: dict | None = None


class CreateOrderInput(BaseModel):
    origin: str = Field(..., min_length=1, description="起运地，例如：深圳")
    destination: str = Field(..., min_length=1, description="目的地，例如：洛杉矶")
    pieces: int = Field(..., ge=1, le=9999, description="件数")
    weight_kg: float = Field(..., gt=0, le=100000, description="总重量（KG）")
    item_name: str = Field(..., min_length=1, description="主要物品名称，例如：手机壳")
    customer_reference: str | None = Field(
        default=None, description="客户参考号1（如不传则自动生成）"
    )


class OrderCreated(BaseModel):
    customernumber: str
    systemnumber: str
    waybillnumber: str
    isRemote: bool = False


class TrackEvent(BaseModel):
    time: datetime
    location: str
    status: str


class TrackOutput(BaseModel):
    query: str
    waybillnumber: str
    latest_status: str
    latest_location: str
    latest_time: datetime
    events: list[TrackEvent]

