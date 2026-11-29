"""MCP server, served over streamable HTTP at /mcp.

The tools are generated from the REST API's own OpenAPI schema when the app starts:
every operation becomes a tool named after its `operationId`, with an input schema
built from its path/query parameters and request body, and a call to a tool runs the
real REST route in-process (same validation, permissions and errors). Adding or
changing a route changes the MCP server with no extra code. Operations that make
no sense for an AI client are listed in `EXCLUDED` with the reason;
`tests/test_mcp.py` fails if an entry there goes stale, and CI fails if
`docs/mcp-tools.json` (the published tool list) differs from what the code serves.

Auth: `Authorization: Bearer <API key>` (a session token works too), or `?key=<API
key>` on the URL for clients that only take a URL. The transport is stateless (JSON
responses, no session affinity), so any number of backend replicas can serve it.
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from zollo_platform import mcp as platform_mcp
from zollo_platform.mcp import MCP_PATH, OpenAPIMCP, Operation, ToolOptions, tools_document

from app.config import settings
from app.db import AsyncSessionLocal
from app.models.user import User
from app.services import user_service

__all__ = [
    "EXCLUDED",
    "INSTRUCTIONS",
    "MCP_PATH",
    "SERVER_NAME",
    "Operation",
    "build_operations",
    "create_mcp",
    "tools_document",
]

SERVER_NAME = "navi"

INSTRUCTIONS = """\
Navi gives every user one simple public page for their important links, at
<public URL>/<handle>: avatar, title, tagline, a row of social icons, and link cards
grouped under section headings. These tools act as the user who owns the API key.

* get_my_page reads the user's page (404 until they have created one).
* save_my_page creates or REPLACES the whole page: send every section and link you
  want to keep, in display order. Read the page first and change only what was asked.
* list_icons gives the icon names accepted for social icons and links; check_handle
  tells whether a handle is free. URLs must start with https://, http:// or mailto:.
* Themes (colors, fonts, buttons, backgrounds) live in the page's `theme`;
  list_backgrounds shows the curated gallery.
* Uploads (avatar, background image) take the image as base64.
"""

# Operations that are not exposed as tools, and why. Everything else is.
EXCLUDED: dict[str, str] = {
    "health": "Infrastructure probe.",
    "readiness": "Infrastructure probe.",
    "login": "MCP clients authenticate with an API key.",
    "register": "MCP clients authenticate with an API key.",
    "auth_config": "Only tells the sign-in page what to render.",
    "update_me": "Changing the password needs a password sign-in, not an API key.",
    "list_api_keys": "API keys can't manage API keys.",
    "create_api_key": "API keys can't manage API keys.",
    "revoke_api_key": "API keys can't manage API keys.",
    "get_avatar": "Returns image bytes; page data carries the avatar URL.",
    "get_page_background": "Returns image bytes; page data carries the image URL.",
    "get_background_image": "Returns image bytes; the gallery carries the image URLs.",
    "lookup_domain": "Used by the SPA and the TLS issuer on custom domains.",
}

FILE_DESCRIPTION = "The image file, base64-encoded (PNG, JPEG, WebP or GIF)."
UNAUTHORIZED = (
    "An API key is required: send 'Authorization: Bearer navi_…'. "
    "Create one in Navi under Account → AI tools."
)
_OPTIONS = ToolOptions(excluded=EXCLUDED, file_description=FILE_DESCRIPTION)


def build_operations(spec: dict[str, Any]) -> dict[str, Operation]:
    """The tools generated from an OpenAPI spec, keyed by operationId."""
    return platform_mcp.build_operations(spec, _OPTIONS)


async def _resolve_user(token: str) -> User | None:
    async with AsyncSessionLocal() as db:
        return await user_service.resolve_token(db, token)


def create_mcp(app: FastAPI) -> OpenAPIMCP:
    """Navi's MCP server for `app` (call `.mount()` once the API routes are added)."""
    return OpenAPIMCP(
        app,
        name=SERVER_NAME,
        title="Navi",
        version=settings.app_version,
        instructions=INSTRUCTIONS,
        website_url=settings.public_url,
        excluded=EXCLUDED,
        resolve_user=_resolve_user,
        unauthorized_detail=UNAUTHORIZED,
        file_description=FILE_DESCRIPTION,
        # Uploads arrive base64-encoded inside JSON.
        max_request_body_size=max(settings.max_avatar_bytes, settings.max_background_bytes) * 2
        + 64 * 1024,
    )
