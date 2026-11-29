"""Navi FastAPI application: REST API at /api, MCP server at /mcp."""
from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from zollo_platform.errors import install_error_handler
from zollo_platform.mcp import MCP_PATH
from zollo_platform.observability import install_observability

from app.api.routes import api_router
from app.config import settings
from app.mcp_server import create_mcp

DESCRIPTION = """\
Navi gives everyone one simple page for their important links, public at
`/<handle>`.

* Read any page anonymously with `GET /api/pages/{handle}`.
* Sign up or sign in with `POST /api/auth/register` / `POST /api/auth/login`, then send
  `Authorization: Bearer <token>` to create and edit your own page at `/api/pages/me`.
* For scripts and AI tools, create a personal API key (`navi_…`) in the app under
  Account → AI tools and send it the same way.
* The same operations are **MCP tools** over streamable HTTP at `/mcp`, generated from
  this schema: each tool is named after the `operationId` of its REST counterpart.
"""


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    async with mcp.lifespan():
        yield


app = FastAPI(
    title="Navi", description=DESCRIPTION, version=settings.app_version, lifespan=lifespan
)
mcp = create_mcp(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# JSON logs with request ids, Prometheus metrics at /metrics; ?key= is redacted.
install_observability(app, service="navi")
install_error_handler(app)

app.include_router(api_router)
mcp.mount()


@app.get("/", include_in_schema=False)
async def root() -> dict:
    return {"name": "Navi", "version": app.version, "docs": "/docs", "mcp": MCP_PATH}
