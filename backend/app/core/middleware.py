"""Work done around every request."""

import logging
import secrets
import time

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.errors import error_response

logger = logging.getLogger("kweli.request")


class RequestIdMiddleware:
    """Gives each request a number, writes one log line, and turns a crash into a safe error.

    A person can quote the number, and we can find the matching log line. The log holds the path but not
    the text after "?", which may contain personal details.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = f"req_{secrets.token_hex(8)}"
        scope.setdefault("state", {})["request_id"] = request_id
        started = time.perf_counter()
        status = 0

        async def send_with_id(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                headers = MutableHeaders(scope=message)
                headers["X-Request-ID"] = request_id
                headers.setdefault("Cache-Control", "no-store")  # private unless an endpoint says otherwise
            await send(message)

        try:
            await self.app(scope, receive, send_with_id)
        except Exception:
            logger.exception("%s crashed", request_id)
            if status:  # part of the answer has already gone, so it cannot be replaced
                raise
            response = error_response(
                500, "internal_error", "Something went wrong on our side. Please try again.", request_id
            )
            await response(scope, receive, send_with_id)
        finally:
            milliseconds = (time.perf_counter() - started) * 1000
            logger.info(
                "%s %s %s %d %.0fms", request_id, scope["method"], scope["path"], status, milliseconds
            )


class CrossSiteMiddleware:
    """Refuses changes that another website tries to make in a visitor's name (CSRF).

    A browser always states the Origin of such a request, and another site cannot add our own header.
    """

    def __init__(self, app: ASGIApp, site_url: str) -> None:
        self.app = app
        self.origin = site_url.rstrip("/")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and scope["method"] not in ("GET", "HEAD", "OPTIONS"):
            headers = Headers(scope=scope)
            if headers.get("origin") != self.origin or headers.get("x-kweli-request") != "1":
                response = error_response(
                    403,
                    "csrf_failed",
                    "This request did not come from the KWELI website.",
                    scope["state"]["request_id"],
                )
                await response(scope, receive, send)
                return
        await self.app(scope, receive, send)
