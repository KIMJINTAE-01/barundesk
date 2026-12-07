"""WordPress REST API 최소 클라이언트 (표준 라이브러리만 사용).

인증은 워드프레스 '애플리케이션 비밀번호'를 쓴다. 값은 운영자가 저장소 루트의
.env에 직접 넣으며, 이 모듈은 비밀번호를 출력하거나 기록하지 않는다.
"""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_KEYS = ("WP_URL", "WP_USER", "WP_APP_PASSWORD")
LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")


class WPError(Exception):
    pass


def load_env(path: Path = ROOT / ".env") -> dict[str, str]:
    """.env를 읽는다. 같은 이름의 환경 변수가 있으면 그것이 우선한다."""
    env: dict[str, str] = {}
    if path.exists():
        for raw in path.read_text(encoding="utf-8-sig").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    for key in ENV_KEYS:
        if os.environ.get(key):
            env[key] = os.environ[key]
    missing = [k for k in ENV_KEYS if not env.get(k)]
    if missing:
        raise WPError(f".env에 {', '.join(missing)} 값이 없습니다. .env.example을 참고하세요.")
    return env


def _is_local(host: str) -> bool:
    return host in LOCAL_HOSTS or host.endswith((".localhost", ".test"))


def block_attrs(attrs: dict) -> str:
    """블록 주석에 넣을 JSON. 워드프레스 직렬화 규칙처럼 -- < > & 를 이스케이프한다."""
    s = json.dumps(attrs, ensure_ascii=False, separators=(",", ":"))
    for a, b in (("--", "\\u002d\\u002d"), ("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026")):
        s = s.replace(a, b)
    return s


class WP:
    def __init__(self, url: str, user: str, app_password: str, timeout: int = 30):
        self.url = url.rstrip("/")
        parts = urllib.parse.urlsplit(self.url)
        host = parts.hostname or ""
        if parts.scheme != "https" and not _is_local(host):
            raise WPError("WP_URL은 https:// 로 시작해야 합니다 (비밀번호가 평문으로 전송되지 않도록).")
        self.timeout = timeout
        token = base64.b64encode(f"{user}:{app_password}".encode("utf-8")).decode("ascii")
        self._auth = f"Basic {token}"
        self.pretty = self._detect_pretty_permalinks()

    # -- 내부 --------------------------------------------------------------
    def _endpoint(self, route: str, params: dict | None, pretty: bool) -> str:
        query = urllib.parse.urlencode(params or {}, doseq=True)
        if pretty:
            return f"{self.url}/wp-json{route}" + (f"?{query}" if query else "")
        base = f"{self.url}/?rest_route={urllib.parse.quote(route, safe='/')}"
        return base + (f"&{query}" if query else "")

    def _send(self, method: str, url: str, body: dict | None, auth: bool = True):
        data = None
        headers = {"Accept": "application/json", "User-Agent": "barundesk-setup/0.1"}
        if auth:
            headers["Authorization"] = self._auth
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json; charset=utf-8"
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            try:
                detail = json.loads(e.read().decode("utf-8")).get("message", "")
            except Exception:
                detail = ""
            path = urllib.parse.urlsplit(url).path
            raise WPError(f"{method} {path} → HTTP {e.code} {detail}".strip()) from None
        except urllib.error.URLError as e:
            raise WPError(f"{self.url}에 연결할 수 없습니다: {e.reason}") from None

    def _detect_pretty_permalinks(self) -> bool:
        for pretty in (True, False):
            try:
                root = self._send("GET", self._endpoint("/", None, pretty), None, auth=False)
            except WPError:
                continue
            if isinstance(root, dict) and "namespaces" in root:
                return pretty
        raise WPError(f"{self.url}에서 REST API를 찾을 수 없습니다. 주소와 사이트 상태를 확인하세요.")

    # -- 공개 --------------------------------------------------------------
    def get(self, route: str, **params):
        return self._send("GET", self._endpoint(route, params, self.pretty), None)

    def post(self, route: str, body: dict, **params):
        return self._send("POST", self._endpoint(route, params, self.pretty), body)

    def trash(self, route: str):
        """휴지통으로 옮긴다. 영구 삭제(force=true)는 이 클라이언트에서 하지 않는다."""
        return self._send("DELETE", self._endpoint(route, None, self.pretty), None)


def connect() -> WP:
    env = load_env()
    return WP(env["WP_URL"], env["WP_USER"], env["WP_APP_PASSWORD"])
