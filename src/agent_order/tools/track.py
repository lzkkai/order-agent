from __future__ import annotations

from agent_order.errors import AgentOrderError, NotFoundError, UpstreamError, ValidationError
from agent_order.logistics_api.mock import get_mock_api
from agent_order.models import ToolResult


def track_shipment(query: str) -> dict:
    """
    查询轨迹（Mock）。

    query 可传：
    - 运单号 waybillnumber（例如 EV2145664012CN）
    - 客户参考号 customernumber（例如 T620200611-1001）
    - 或者用户习惯的 “#12345”（会先去掉 #）
    """

    q = (query or "").strip()
    if not q:
        raise ValidationError("query 不能为空（请提供运单号或客户参考号）")
    if q.startswith("#"):
        q = q[1:].strip()
    if not q:
        raise ValidationError("query 不能为空（请提供运单号或客户参考号）")

    try:
        tracked = get_mock_api().track(q)
    except NotFoundError as e:
        result = ToolResult(status="error", message=str(e), data={"query": q})
        return result.model_dump(mode="json")
    except AgentOrderError:
        raise
    except Exception as e:  # noqa: BLE001
        raise UpstreamError(f"查询轨迹失败：{e}") from e

    result = ToolResult(
        status="success",
        message="查询成功",
        data=tracked.model_dump(mode="json"),
    )
    return result.model_dump(mode="json")

