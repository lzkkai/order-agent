from __future__ import annotations

from abc import ABC, abstractmethod

from agent_order.models import CreateOrderInput, OrderCreated, TrackOutput


class LogisticsApi(ABC):
    @abstractmethod
    def create_order(self, payload: CreateOrderInput) -> OrderCreated:
        raise NotImplementedError

    @abstractmethod
    def track(self, query: str) -> TrackOutput:
        raise NotImplementedError

