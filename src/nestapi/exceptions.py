"""Exceptions raised by the NestAPI client."""

from __future__ import annotations

from typing import Any


class ApiError(Exception):
    """The server answered with ``success: false``.

    Branch on ``error_code``, not on the message, which may change.
    Unrecognized codes land here directly.

    Attributes:
        error_code: Value of ``error.code``; empty if the server sent none.
        status: HTTP status code.
        details: Value of ``error.details``: a list for ``PARAM_NOT_FOUND``,
            or a service-defined object for ``INVALID_PARAM_VALUE``.
    """

    # The defaults let pickle rebuild the exception from its message alone;
    # the attributes are then restored from the instance dict.
    def __init__(
        self,
        message: str = "",
        error_code: str = "",
        status: int = 0,
        details: Any = None,
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.status = status
        self.details = details


class BadRequestError(ApiError):
    """BAD_REQUEST: the request is malformed or invalid."""


class ServiceOrResultNotFoundError(ApiError):
    """NOT_FOUND: the service or the API version does not exist."""


ServiceNotFoundError = ServiceOrResultNotFoundError


class UnauthorizedError(ApiError):
    """UNAUTHORIZED: the API key is invalid or missing."""


class ForbiddenError(ApiError):
    """FORBIDDEN: the request is not allowed."""


class ValidationError(ApiError):
    """PARAM_NOT_FOUND or INVALID_PARAM_VALUE: the server rejected parameters."""


class RateLimitError(ApiError):
    """Legacy exception retained for compatibility; not mapped by the PHP client."""


class UpstreamUnavailableError(ApiError):
    """UPSTREAM_UNAVAILABLE: the upstream service is unavailable."""


class EmptyAnswerError(ApiError):
    """EMPTY_ANSWER: the request succeeded but returned no data."""


class ServerError(ApiError):
    """Any other error code with an HTTP status of 500 or above."""


class TransportError(Exception):
    """No usable API answer arrived.

    Raised for a network failure, a non-JSON body, or a body that does not
    follow the API format. Deliberately not an :class:`ApiError`.
    """
