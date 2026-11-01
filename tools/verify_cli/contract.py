from pathlib import Path
from typing import Any

import requests
import yaml
from openapi_core import OpenAPI
from openapi_core.contrib.requests import RequestsOpenAPIRequest, RequestsOpenAPIResponse

HTTP_METHODS = {"get", "post", "put", "patch", "delete"}


class Contract:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._openapi = OpenAPI.from_file_path(str(path))
        self._raw: dict[str, Any] = yaml.safe_load(path.read_text())

    def operations(self) -> set[str]:
        paths: dict[str, dict[str, Any]] = self._raw.get("paths", {})
        return {
            f"{method.upper()} {route}"
            for route, item in paths.items()
            for method in item
            if method in HTTP_METHODS
        }

    def validate(self, response: requests.Response) -> str | None:
        try:
            self._openapi.validate_response(
                RequestsOpenAPIRequest(response.request),
                RequestsOpenAPIResponse(response),
            )
        except Exception as exc:
            causes = [str(exc)]
            cause = exc.__cause__
            while cause is not None:
                causes.append(str(cause))
                cause = cause.__cause__
            return " <- ".join(causes)
        return None
