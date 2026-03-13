from __future__ import annotations


class AgentOrderError(Exception):
    """Base error for this project."""


class ValidationError(AgentOrderError):
    """User input / tool input is invalid."""


class NotFoundError(AgentOrderError):
    """Requested entity does not exist."""


class UpstreamError(AgentOrderError):
    """API call failed (real or mocked)."""

