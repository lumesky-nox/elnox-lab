"""Direct Browser Use cloud browser provider."""

from __future__ import annotations

import logging
from typing import Any, Optional

from agent.secret_scope import get_secret
from plugins.browser._common import CloudBrowserProvider

logger = logging.getLogger(__name__)

_BASE_URL = "https://api.browser-use.com/api/v3"


class BrowserUseBrowserProvider(CloudBrowserProvider):
    """Browser Use (https://browser-use.com) cloud browser backend."""

    provider_id = "browser-use"
    label = "Browser Use"
    release_method = "patch"
    release_path = "/browsers/{session_id}"
    # Keep the direct provider for existing direct configurations.
    setup_tag = None

    def _get_config_or_none(self) -> Optional[dict[str, Any]]:
        from tools.tool_backend_helpers import NOUS_MANAGED_PROVIDER, read_selection
        if read_selection("browser") == NOUS_MANAGED_PROVIDER:
            return None
        api_key = get_secret("BROWSER_USE_API_KEY")
        return {"api_key": api_key, "base_url": _BASE_URL} if api_key else None

    def _get_config(self) -> dict[str, Any]:
        from tools.tool_backend_helpers import NOUS_MANAGED_PROVIDER, read_selection, retired_managed_selection_error
        if read_selection("browser") == NOUS_MANAGED_PROVIDER:
            raise ValueError(retired_managed_selection_error("browser"))
        config = self._get_config_or_none()
        if config is None:
            raise ValueError("Browser Use requires a direct BROWSER_USE_API_KEY credential.")
        return config

    def _headers(self, config: dict[str, Any]) -> dict[str, str]:
        return {"Content-Type": "application/json", "X-Browser-Use-API-Key": config["api_key"]}

    def _release_body(self, config: dict[str, Any]) -> dict[str, object]:
        return {"action": "stop"}

    def create_session(self, task_id: str) -> dict[str, object]:
        config = self._get_config()
        response = self._post_create(f"{config['base_url']}/browsers", self._headers(config), {}, wrap_errors=True)
        self._check_created(response)

        session_data = response.json()
        session_name = self._session_name(task_id)
        logger.info("Created Browser Use session %s", session_name)
        return {
            "session_name": session_name,
            "bb_session_id": session_data["id"],
            "cdp_url": session_data.get("cdpUrl") or session_data.get("connectUrl") or "",
            # Fixed server-side lifetime: keep the API's authority so an expired CDP endpoint is retired.
            "expires_at": session_data.get("timeoutAt"),
            "features": {"browser_use": True},
        }
