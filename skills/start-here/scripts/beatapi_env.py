#!/usr/bin/env python3
"""Shared BeatAPI environment, brand .env resolution, MCP detection, and locked API origin.

Resolution order (highest priority first, matching TOOLS.md):
  1. Process environment (`os.environ`)
  2. Active brand `.env` (`<root>/brands/<slug>/.env` via `brands/active`, or `<root>/brand/.env`)
  3. Workspace `.env` (`<root>/.env`)

Security invariant:
  Production BeatAPI requests are strictly locked to `https://api.beatapi.io` (and MCP
  `https://beatapi.io/mcp`). Environment variables can NEVER redirect Bearer credentials
  to an arbitrary origin, and cross-origin HTTP redirects never receive Authorization headers.
  Unit tests inject transport callables instead.

Python 3.9+ standard library only.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Tuple

BEATAPI_ORIGIN = "https://api.beatapi.io"
BEATAPI_MCP_URL = "https://beatapi.io/mcp"


class SafeBeatAPIRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Strip Authorization and refuse cross-origin redirects away from api.beatapi.io."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed_new = urllib.parse.urlsplit(urllib.parse.urljoin(req.full_url, newurl))
        parsed_allowed = urllib.parse.urlsplit(BEATAPI_ORIGIN)
        if parsed_new.scheme != parsed_allowed.scheme or parsed_new.netloc.lower() != parsed_allowed.netloc.lower():
            raise urllib.error.HTTPError(
                req.full_url,
                code,
                f"Refused cross-origin redirect from {BEATAPI_ORIGIN} to {parsed_new.scheme}://{parsed_new.netloc}",
                headers,
                fp,
            )
        new_req = super().redirect_request(req, fp, code, msg, headers, newurl)
        return new_req


_BEATAPI_OPENER = urllib.request.build_opener(SafeBeatAPIRedirectHandler())


def beatapi_urlopen(req, timeout: float = 90.0):
    """Open a BeatAPI HTTPS request using the redirect-safe opener."""
    url = req.full_url if isinstance(req, urllib.request.Request) else str(req)
    parsed = urllib.parse.urlsplit(url)
    allowed = urllib.parse.urlsplit(BEATAPI_ORIGIN)
    if parsed.scheme != allowed.scheme or parsed.netloc.lower() != allowed.netloc.lower():
        raise ValueError(f"Refusing to send BeatAPI credentials to non-official origin: {url}")
    return _BEATAPI_OPENER.open(req, timeout=timeout)


def parse_env_file(path: Path | str) -> Dict[str, str]:
    """Return KEY=VALUE entries from *path* without executing shell code."""
    entries: Dict[str, str] = {}
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError:
        return entries

    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].lstrip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'\"")
        if key and value != "":
            entries[key] = value
    return entries


def resolve_brand_dir(root: Path | str = ".", slug: Optional[str] = None) -> Path:
    """Resolve a brand directory: explicit slug, `./brands/active` pointer, then `./brand/`."""
    root_path = Path(root)
    if slug:
        return root_path / "brands" / str(slug)

    active_pointer = root_path / "brands" / "active"
    try:
        active_slug = active_pointer.read_text(encoding="utf-8").strip()
    except OSError:
        active_slug = ""
    if active_slug:
        return root_path / "brands" / active_slug
    return root_path / "brand"


def _source_name(root: Path, path: Path) -> str:
    root_resolved = root.resolve()
    path_resolved = path.resolve()
    try:
        return path_resolved.relative_to(root_resolved).as_posix()
    except ValueError:
        return str(path_resolved)


def _env_file_path(root: Path, env_file: Optional[str]) -> Optional[Path]:
    if not env_file:
        return None
    path = Path(env_file).expanduser()
    return path if path.is_absolute() else root / path


def resolve_requested_brand(
    root: Path | str = ".",
    brand: Optional[str] = None,
    brand_dir: Optional[str | Path] = "auto",
) -> Optional[Path]:
    root_path = Path(root)
    if brand_dir == "auto":
        return resolve_brand_dir(root_path, brand)
    if brand_dir is not None:
        candidate = Path(brand_dir).expanduser()
        return candidate if candidate.is_absolute() else root_path / candidate
    if brand:
        return resolve_brand_dir(root_path, brand)
    return None


def resolve_env(
    root: Path | str = ".",
    brand: Optional[str] = None,
    brand_dir: Optional[str | Path] = "auto",
    base: Optional[Mapping[str, str]] = None,
    env_file: Optional[str] = ".env",
) -> Tuple[Dict[str, str], List[str]]:
    """Merge workspace `.env`, active brand `.env`, and process env (process env wins, brand overrides root)."""
    root_path = Path(root).expanduser().resolve()
    resolved_brand = resolve_requested_brand(root_path, brand, brand_dir)
    source_base = os.environ if base is None else base
    merged: Dict[str, str] = {}
    sources: List[str] = []
    loaded_paths = set()

    def overlay(path: Optional[Path]) -> None:
        if path is None or not path.is_file():
            return
        resolved = path.resolve()
        if resolved in loaded_paths:
            return
        parsed = parse_env_file(path)
        for k, v in parsed.items():
            if str(v).strip():
                merged[k] = v
        sources.append(_source_name(root_path, path))
        loaded_paths.add(resolved)

    # Lowest priority first: workspace .env -> active brand .env -> explicit process env
    overlay(_env_file_path(root_path, env_file))
    if resolved_brand is not None:
        overlay(Path(resolved_brand) / ".env")
    for k, v in source_base.items():
        if v is not None and str(v).strip() != "":
            merged[k] = str(v)
    sources.append("process")
    return merged, sources


def resolve_beatapi_key(
    root: Path | str = ".",
    brand: Optional[str] = None,
    brand_dir: Optional[str | Path] = "auto",
    base: Optional[Mapping[str, str]] = None,
    env_file: Optional[str] = ".env",
) -> str:
    """Resolve BEATAPI_API_KEY across process env, workspace `.env`, and active brand `.env`."""
    merged, _ = resolve_env(root=root, brand=brand, brand_dir=brand_dir, base=base, env_file=env_file)
    return str(merged.get("BEATAPI_API_KEY", "")).strip()


def is_mcp_connected(
    root: Path | str = ".",
    merged_env: Optional[Mapping[str, str]] = None,
) -> bool:
    """Detect explicit BeatAPI MCP configuration in env or workspace MCP config files."""
    env_map = os.environ if merged_env is None else merged_env
    flag = str(env_map.get("BEATAPI_MCP_CONNECTED", "")).strip().lower()
    if flag in ("1", "true", "yes", "on"):
        return True

    root_path = Path(root).expanduser().resolve()
    for rel in (".mcp.json", ".claude/mcp.json", ".cursor/mcp.json"):
        cfg_path = root_path / rel
        if not cfg_path.is_file():
            continue
        try:
            raw = cfg_path.read_text(encoding="utf-8")
            parsed = json.loads(raw)
        except (OSError, ValueError):
            continue
        serialized = json.dumps(parsed).lower()
        if "beatapi.io/mcp" in serialized:
            return True
    return False
