"""Dynamic sync and async Python clients for the NestAPI web services."""

from .client import AsyncNestApi, NestApi
from .exceptions import (
    ApiError,
    BadRequestError,
    EmptyAnswerError,
    ForbiddenError,
    RateLimitError,
    ServerError,
    ServiceOrResultNotFoundError,
    ServiceNotFoundError,
    TransportError,
    UnauthorizedError,
    UpstreamUnavailableError,
    ValidationError,
)
from .response import Response

__version__ = "2.0.0"

__all__ = [
    "ApiError",
    "AsyncNestApi",
    "BadRequestError",
    "EmptyAnswerError",
    "ForbiddenError",
    "NestApi",
    "RateLimitError",
    "Response",
    "ServerError",
    "ServiceOrResultNotFoundError",
    "ServiceNotFoundError",
    "TransportError",
    "UnauthorizedError",
    "UpstreamUnavailableError",
    "ValidationError",
    "__version__",
]
