import pytest
from starlette.datastructures import Headers
from starlette.requests import Request

from src.services.csrf_service import CSRFValidationError, validate_origin

ALLOWED_ORIGIN = "http://localhost:3000"


def _request_with_headers(headers: dict[str, str]) -> Request:
    scope = {
        "type": "http",
        "headers": Headers(headers).raw,
        "method": "POST",
    }
    return Request(scope)


def test_valid_origin_is_accepted() -> None:
    request = _request_with_headers({"origin": ALLOWED_ORIGIN})
    validate_origin(request, ALLOWED_ORIGIN)  # no exception


def test_invalid_origin_is_rejected() -> None:
    request = _request_with_headers({"origin": "http://evil.example"})
    with pytest.raises(CSRFValidationError):
        validate_origin(request, ALLOWED_ORIGIN)


def test_missing_origin_falls_back_to_referer() -> None:
    request = _request_with_headers({"referer": f"{ALLOWED_ORIGIN}/login"})
    validate_origin(request, ALLOWED_ORIGIN)  # no exception


def test_missing_origin_and_referer_is_rejected() -> None:
    request = _request_with_headers({})
    with pytest.raises(CSRFValidationError):
        validate_origin(request, ALLOWED_ORIGIN)


def test_invalid_referer_is_rejected() -> None:
    request = _request_with_headers({"referer": "http://evil.example/x"})
    with pytest.raises(CSRFValidationError):
        validate_origin(request, ALLOWED_ORIGIN)
