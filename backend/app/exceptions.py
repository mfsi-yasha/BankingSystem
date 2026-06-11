"""Banking System — Custom Exception Hierarchy & Global Handlers."""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse


# ── Base Exception ────────────────────────────────────────────────────────────


class BankingException(Exception):
    """Base exception for all Banking System domain errors."""

    def __init__(
        self,
        detail: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_code: str = "INTERNAL_ERROR",
    ) -> None:
        self.detail = detail
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(detail)


# ── Concrete Exceptions ──────────────────────────────────────────────────────


class NotFoundError(BankingException):
    """Raised when a requested resource does not exist."""

    def __init__(
        self,
        detail: str = "Resource not found",
        resource: str | None = None,
        resource_id: str | None = None,
    ) -> None:
        self.resource = resource
        self.resource_id = resource_id
        super().__init__(
            detail=detail,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="NOT_FOUND",
        )


class ValidationError(BankingException):
    """Raised when input data fails domain validation (beyond Pydantic)."""

    def __init__(self, detail: str = "Validation failed") -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="VALIDATION_ERROR",
        )


class AuthenticationError(BankingException):
    """Raised when credentials are missing or invalid."""

    def __init__(self, detail: str = "Authentication failed") -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTHENTICATION_ERROR",
        )


class AuthorizationError(BankingException):
    """Raised when an authenticated user lacks permission."""

    def __init__(self, detail: str = "Insufficient permissions") -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="AUTHORIZATION_ERROR",
        )


class ConflictError(BankingException):
    """Raised on duplicate resources or state conflicts (e.g. double transfer)."""

    def __init__(self, detail: str = "Resource conflict") -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_409_CONFLICT,
            error_code="CONFLICT",
        )


# ── Global Exception Handlers ────────────────────────────────────────────────


def register_exception_handlers(app: FastAPI) -> None:
    """Attach global handlers so every error returns a consistent JSON shape."""

    @app.exception_handler(BankingException)
    async def banking_exception_handler(
        request: Request, exc: BankingException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.error_code,
                    "detail": exc.detail,
                    "path": str(request.url.path),
                },
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """Catch-all for unexpected errors — log and return 500."""
        import logging

        logging.getLogger(__name__).exception("Unhandled exception", exc_info=exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "detail": "An unexpected error occurred.",
                    "path": str(request.url.path),
                },
            },
        )
