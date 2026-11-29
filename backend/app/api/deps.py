"""Shared FastAPI dependencies: authentication (zollo_platform.auth)."""
from __future__ import annotations

from zollo_platform.auth import BearerAuth

from app.core.security import is_api_key
from app.db import get_db
from app.services import user_service

auth = BearerAuth(
    get_db=get_db,
    resolve_token=user_service.resolve_token,
    is_api_key=is_api_key,
    description="A session token from POST /api/auth/login, or a personal API key (navi_…).",
)
bearer_scheme = auth.scheme

# The caller; 401 without a valid session token or API key.
get_current_user = auth.get_current_user
# The caller signed in with email + password: API keys are refused, so a leaked key
# can't mint more keys or change the account's password.
get_session_user = auth.get_session_user
# The caller if a valid bearer token was sent, else None.
get_optional_user = auth.get_optional_user
# Admins only (403 otherwise).
get_admin_user = auth.get_admin_user
