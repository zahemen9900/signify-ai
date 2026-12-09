from __future__ import annotations

from collections.abc import Mapping
from typing import Any


class SignifyError(Exception):
    """Base exception returned by the Signify API client."""

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        request_id: str | None = None,
        param: str | None = None,
        retryable: bool = False,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.request_id = request_id
        self.param = param
        self.retryable = retryable
        self.status_code = status_code


class ConfigurationError(SignifyError):
    pass


class AuthenticationError(SignifyError):
    pass


class PermissionDeniedError(SignifyError):
    pass


class ValidationError(SignifyError):
    pass


class RateLimitError(SignifyError):
    pass


class QuotaExceededError(RateLimitError):
    pass


class ComputeQuotaExceededError(QuotaExceededError):
    pass


class FeatureUnavailableError(SignifyError):
    pass


class APITimeoutError(SignifyError):
    pass


class APIConnectionError(SignifyError):
    pass


class ConflictError(SignifyError):
    pass


class UpstreamInferenceError(SignifyError):
    pass


class InternalServerError(SignifyError):
    pass


class StreamError(SignifyError):
    pass


_TYPE_MAP: dict[str, type[SignifyError]] = {
    "authentication_error": AuthenticationError,
    "permission_error": PermissionDeniedError,
    "validation_error": ValidationError,
    "rate_limit_error": RateLimitError,
    "quota_error": QuotaExceededError,
    "feature_unavailable_error": FeatureUnavailableError,
    "timeout_error": APITimeoutError,
    "conflict_error": ConflictError,
    "upstream_inference_error": UpstreamInferenceError,
    "internal_server_error": InternalServerError,
}


def error_from_response(status_code: int, payload: Any, request_id: str | None) -> SignifyError:
    envelope: Mapping[str, Any] = payload if isinstance(payload, Mapping) else {}
    error = envelope.get("error")
    details: Mapping[str, Any] = error if isinstance(error, Mapping) else {}
    error_type = str(details.get("type") or "")
    code = str(details.get("code") or "") or None
    message = str(details.get("message") or f"Signify API request failed ({status_code})")
    request_id = str(details.get("request_id") or request_id or "") or None
    param = str(details.get("param") or "") or None
    retryable = bool(details.get("retryable", status_code >= 500))
    cls = _TYPE_MAP.get(error_type)
    if cls is None:
        cls = {
            401: AuthenticationError,
            403: PermissionDeniedError,
            409: ConflictError,
            422: ValidationError,
            429: RateLimitError,
            503: FeatureUnavailableError,
        }.get(status_code, InternalServerError if status_code >= 500 else SignifyError)
    if code == "quota_exceeded":
        cls = QuotaExceededError
    if code == "compute_quota_exceeded":
        cls = ComputeQuotaExceededError
    return cls(
        message,
        code=code,
        request_id=request_id,
        param=param,
        retryable=retryable,
        status_code=status_code,
    )
