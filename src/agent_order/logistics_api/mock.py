from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from random import Random
from typing import Final

from agent_order.errors import NotFoundError
from agent_order.models import CreateOrderInput, OrderCreated, TrackEvent, TrackOutput


@dataclass(frozen=True)
class _StoredOrder:
    created: OrderCreated
    origin: str
    destination: str
    created_at: datetime


class MockLogisticsApi:
    """
    Mock 实现：模拟“批量下单/创建运单”与“查询轨迹”。

    - 不做外部网络请求
    - 生成稳定的系统单号/运单号
    - 把订单存进内存，track 时根据时间推进生成轨迹节点
    """

    _rng: Final[Random]
    _orders_by_waybill: dict[str, _StoredOrder]
    _orders_by_customer_ref: dict[str, _StoredOrder]

    def __init__(self, seed: int = 7) -> None:
        self._rng = Random(seed)
        self._orders_by_waybill = {}
        self._orders_by_customer_ref = {}

    def create_order(self, payload: CreateOrderInput) -> OrderCreated:
        now = datetime.now(UTC)
        customer_ref = payload.customer_reference or self._gen_customer_ref(now)

        systemnumber = self._gen_systemnumber(now)
        waybillnumber = self._gen_waybillnumber()

        created = OrderCreated(
            customernumber=customer_ref,
            systemnumber=systemnumber,
            waybillnumber=waybillnumber,
            isRemote=self._is_remote(payload.destination),
        )
        stored = _StoredOrder(
            created=created,
            origin=payload.origin,
            destination=payload.destination,
            created_at=now,
        )
        self._orders_by_waybill[created.waybillnumber] = stored
        self._orders_by_customer_ref[created.customernumber] = stored
        return created

    def track(self, query: str) -> TrackOutput:
        stored = self._orders_by_waybill.get(query) or self._orders_by_customer_ref.get(
            query
        )
        if not stored:
            raise NotFoundError(f"未找到单号：{query}（请确认是运单号或客户参考号）")

        now = datetime.now(UTC)
        events = self._build_events(stored, now)
        latest = events[-1]
        return TrackOutput(
            query=query,
            waybillnumber=stored.created.waybillnumber,
            latest_status=latest.status,
            latest_location=latest.location,
            latest_time=latest.time,
            events=events,
        )

    def _build_events(self, stored: _StoredOrder, now: datetime) -> list[TrackEvent]:
        t0 = stored.created_at
        # 4 个阶段：已创建 -> 已揽收 -> 运输中 -> 已送达
        schedule = [
            (t0, stored.origin, "已创建"),
            (t0 + timedelta(hours=6), stored.origin, "已揽收"),
            (t0 + timedelta(days=1, hours=3), "中转中心", "运输中"),
            (t0 + timedelta(days=3, hours=8), stored.destination, "已送达"),
        ]

        events: list[TrackEvent] = []
        for t, loc, status in schedule:
            if t <= now:
                events.append(TrackEvent(time=t, location=loc, status=status))
        if not events:
            events.append(TrackEvent(time=t0, location=stored.origin, status="已创建"))
        return events

    def _gen_customer_ref(self, now: datetime) -> str:
        # 模拟文档中的 customernumber1 形态：T6YYYYMMDD-XXXX
        suffix = self._rng.randint(1000, 9999)
        return f"T6{now:%Y%m%d}-{suffix}"

    def _gen_systemnumber(self, now: datetime) -> str:
        # 用时间戳毫秒模拟 systemnumber
        return str(int(now.timestamp() * 1000))

    def _gen_waybillnumber(self) -> str:
        # 模拟示例：EV2145664012CN（不追求真实校验位）
        mid = self._rng.randint(10**9, 10**10 - 1)
        return f"EV{mid}CN"

    def _is_remote(self, destination: str) -> bool:
        # 简单模拟：某些目的地判为偏远
        remote_keywords = ("阿拉斯加", "夏威夷", "偏远", "Remote")
        return any(k.lower() in destination.lower() for k in remote_keywords)


_singleton: MockLogisticsApi | None = None


def get_mock_api() -> MockLogisticsApi:
    global _singleton
    if _singleton is None:
        _singleton = MockLogisticsApi()
    return _singleton

