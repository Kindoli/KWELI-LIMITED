"""One format for every error. See section 2 of the API specification."""

from collections.abc import Mapping
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

HTTP_ERRORS = {
    400: ("bad_request", "The request cannot be used."),
    404: ("not_found", "We could not find that."),
    405: ("method_not_allowed", "That action is not available here."),
}


class AppError(Exception):
    """Raise this for any expected problem. `message` is shown to people.

    The request's changes are undone, unless `keep_changes` is set. Use that when the failure itself must
    be recorded, such as a wrong code that uses up one attempt.
    """

    def __init__(
        self,
        status: int,
        code: str,
        message: str,
        *,
        fields: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
        keep_changes: bool = False,
    ) -> None:
        super().__init__(code)
        self.status = status
        self.code = code
        self.message = message
        self.fields = fields
        self.headers = headers
        self.keep_changes = keep_changes


class NotFoundError(AppError):
    def __init__(self) -> None:
        super().__init__(404, *HTTP_ERRORS[404])


class FieldError(AppError):
    """A problem with one field, found after the first checks passed."""

    def __init__(self, field: str, message: str) -> None:
        super().__init__(422, "validation_error", "Some fields need attention.", fields={field: message})


def explain(error: Mapping[str, Any]) -> str:
    """Pydantic writes for programmers. These are the common problems in plain words."""
    limits = error.get("ctx", {})
    match error["type"]:
        case "missing":
            return "This is needed."
        case "string_too_short" if limits["min_length"] == 1:
            return "This is needed."
        case "string_too_short":
            return f"Use at least {limits['min_length']} characters."
        case "string_too_long":
            return f"Use at most {limits['max_length']} characters."
        case "extra_forbidden":
            return "This field is not known."
        case "string_pattern_mismatch":
            return "This is not in the right form."
        case "value_error" if "email address" in error["msg"]:
            return "Enter a valid email address."
        case "value_error":
            return str(error["msg"]).removeprefix("Value error, ")
        case _:
            return str(error["msg"])


def error_response(
    status: int,
    code: str,
    message: str,
    request_id: str,
    *,
    fields: Mapping[str, str] | None = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    error: dict[str, object] = {"code": code, "message": message}
    if fields:
        error["fields"] = fields
    return JSONResponse({"error": {**error, "request_id": request_id}}, status, headers)


def add_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error(request: Request, exc: AppError) -> JSONResponse:
        return error_response(
            exc.status,
            exc.code,
            exc.message,
            request.state.request_id,
            fields=exc.fields,
            headers=exc.headers,
        )

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        code, message = HTTP_ERRORS.get(exc.status_code, HTTP_ERRORS[400])
        return error_response(exc.status_code, code, message, request.state.request_id, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        # loc is, for example, ("query", "popular"). The value sent is left out, because it may be private.
        fields = {".".join(str(part) for part in e["loc"][1:]) or "body": explain(e) for e in exc.errors()}
        return error_response(
            422, "validation_error", "Some fields need attention.", request.state.request_id, fields=fields
        )
