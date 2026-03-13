from __future__ import annotations

from pydantic import ValidationError as PydanticValidationError

from agent_order.errors import AgentOrderError, UpstreamError, ValidationError
from agent_order.logistics_api.mock import get_mock_api
from agent_order.models import CreateOrderInput, ToolResult


def create_order(
    origin: str,
    destination: str,
    pieces: int,
    weight_kg: float,
    item_name: str,
    customer_reference: str | None = None,
) -> dict:
    """
    创建运单（Mock）。

    返回：
    - status: success/error
    - message: 面向用户的简短信息
    - data: 结构化结果（customernumber/systemnumber/waybillnumber/isRemote）
    """

    try:
        payload = CreateOrderInput(
            origin=origin,
            destination=destination,
            pieces=pieces,
            weight_kg=weight_kg,
            item_name=item_name,
            customer_reference=customer_reference,
        )
    except PydanticValidationError as e:
        raise ValidationError(str(e)) from e

    try:
        created = get_mock_api().create_order(payload)
    except AgentOrderError:
        raise
    except Exception as e:  # noqa: BLE001
        raise UpstreamError(f"创建运单失败：{e}") from e

    result = ToolResult(
        status="success",
        message="下单成功",
        data=created.model_dump(mode="json"),
    )
    return result.model_dump(mode="json")

