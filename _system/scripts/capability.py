#!/usr/bin/env python3
"""Detect optional public toolsets and emit a value-free capability manifest.

Usage:
  capability.py [--json|--markdown] [--root DIR] [--env-file PATH]
                [--brand SLUG] [--brand-dir [PATH|auto]]

Environment resolution priority (highest first, matching TOOLS.md and beatapi_env.py):
  1. Process environment (`os.environ`)
  2. Active brand `.env` (`./brands/<active>/.env` or `./brand/.env` when present)
  3. Workspace root `.env` (`./.env`)
Only source names and detected provider names are emitted; key values are never
printed. Python 3 standard library only.

A single BEATAPI_API_KEY (or connected BeatAPI MCP at https://beatapi.io/mcp)
unlocks web-scrape, web-search, seo-data, social-data, and creative through
https://api.beatapi.io.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beatapi_env  # noqa: E402

CAPABILITY_ORDER = [
    "web-scrape",
    "web-search",
    "seo-data",
    "social-data",
    "creative",
    "esp",
    "analytics",
    "search-console",
    "ads",
    "social-api",
    "scheduling",
]

BEATAPI_TOOLSETS = (
    "web-scrape",
    "web-search",
    "seo-data",
    "social-data",
    "creative",
)

ESP_PROVIDERS = [
    ("KIT_API_KEY", "kit"),
    ("CONVERTKIT_API_KEY", "kit"),
    ("BEEHIIV_API_KEY", "beehiiv"),
    ("LOOPS_API_KEY", "loops"),
    ("RESEND_API_KEY", "resend"),
    ("MAILCHIMP_API_KEY", "mailchimp"),
    ("HUBSPOT_API_KEY", "hubspot"),
    ("HUBSPOT_ACCESS_TOKEN", "hubspot"),
]
ADS_PROVIDERS = [
    ("META_ACCESS_TOKEN", "meta"),
    ("GOOGLE_ADS_DEVELOPER_TOKEN", "google-ads"),
]
SOCIAL_API_PROVIDERS = [("X_BEARER_TOKEN", "x-api")]
SCHEDULING_PROVIDERS = [
    ("ZERNIO_API_KEY", "zernio"),
    ("BUFFER_ACCESS_TOKEN", "buffer"),
    ("HOOTSUITE_API_KEY", "hootsuite"),
]
ANALYTICS_PROVIDERS = [
    ("GOOGLE_APPLICATION_CREDENTIALS", "ga4-service-account"),
    ("POSTHOG_API_KEY", "posthog"),
]
GSC_PROVIDERS = [("GOOGLE_APPLICATION_CREDENTIALS", "gsc-service-account")]
SEO_DATA_PROVIDERS = [("BEATAPI_API_KEY", "beatapi")]
SOCIAL_DATA_PROVIDERS = [("BEATAPI_API_KEY", "beatapi")]
CREATIVE_PROVIDERS = [("BEATAPI_API_KEY", "beatapi")]

BRAND_FILES = [
    "brand.yaml",
    "product-information.md",
    "marketing-strategy.md",
    "competitor-analysis.md",
    "brand-voice.md",
    "content-strategy.md",
    "voice-profile.md",
    "positioning.md",
    "audience.md",
    "voc.md",
    "competitors.md",
    "creative-kit.md",
    "keyword-plan.md",
    "stack.md",
    "social-canon.md",
    "assets.md",
    "learnings.md",
    "algo-cache.md",
    "preferences.md",
]

CLAUDE_CODE_ENV_HINTS = (
    "CLAUDECODE",
    "CLAUDE_CODE_ENTRYPOINT",
    "CLAUDE_SKILL_DIR",
)
CODEX_ENV_HINTS = (
    "CODEX_CI",
    "CODEX_SANDBOX",
    "CODEX_THREAD_ID",
    "CODEX_CLI",
)
CURSOR_ENV_HINTS = (
    "CURSOR_TRACE_ID",
    "CURSOR_AGENT",
    "CURSOR_CLI",
)
GEMINI_CLI_ENV_HINTS = (
    "GEMINI_CLI",
    "GEMINI_CLI_SYSTEM_SETTINGS_PATH",
)

parse_env_file = beatapi_env.parse_env_file
resolve_brand_dir = beatapi_env.resolve_brand_dir


def resolve_env(root, brand_dir, base, env_file=".env"):
    """Merge process-style values with workspace and brand env-file overlays."""
    return beatapi_env.resolve_env(
        root=root, brand=None, brand_dir=brand_dir, base=base, env_file=env_file
    )


def _has_value(env, key):
    value = env.get(key, "")
    return bool(str(value).strip())


def provider_cap(env, table):
    """Return a capability from an ordered key/provider table without duplicates."""
    providers = []
    seen = set()
    for key, provider in table:
        if _has_value(env, key) and provider not in seen:
            providers.append(provider)
            seen.add(provider)
    return {
        "available": bool(providers),
        "via": providers[0] if providers else None,
        "providers": providers,
    }


def _single_provider(available, provider):
    return {
        "available": available,
        "via": provider if available else None,
        "providers": [provider] if available else [],
    }


def build_manifest(env=None, root=".", brand=None, brand_dir=None, env_file=".env"):
    """Build the deterministic, public-toolset manifest for one workspace."""
    root_path = Path(root).expanduser().resolve()
    # Always resolve active brand .env for key lookup even if --brand-dir wasn't requested
    # for file inventory, so capability detection matches execution billing identity.
    inventory_brand = beatapi_env.resolve_requested_brand(root_path, brand, brand_dir)
    env_brand = inventory_brand if inventory_brand is not None else beatapi_env.resolve_brand_dir(root_path, brand)
    base_env = dict(os.environ if env is None else env)
    merged_env, env_sources = resolve_env(
        root_path, env_brand, base_env, env_file=env_file
    )

    if any(_has_value(merged_env, hint) for hint in CLAUDE_CODE_ENV_HINTS):
        environment = "claude-code"
    elif any(_has_value(merged_env, hint) for hint in CODEX_ENV_HINTS):
        environment = "codex"
    elif any(_has_value(merged_env, hint) for hint in CURSOR_ENV_HINTS):
        environment = "cursor"
    elif any(_has_value(merged_env, hint) for hint in GEMINI_CLI_ENV_HINTS):
        environment = "gemini-cli"
    else:
        environment = "unknown"
    has_key = _has_value(merged_env, "BEATAPI_API_KEY")
    has_mcp = beatapi_env.is_mcp_connected(
        root_path, merged_env, include_user_configs=(env is None)
    )
    beatapi = has_key or has_mcp
    if has_key and has_mcp:
        beatapi_mode = "api_key+mcp"
    elif has_key:
        beatapi_mode = "api_key"
    elif has_mcp:
        beatapi_mode = "mcp"
    else:
        beatapi_mode = "none"

    beatapi_provider = "beatapi" if has_key else "beatapi-mcp"
    in_agent_host = environment in ("claude-code", "codex", "cursor", "gemini-cli")

    capabilities = OrderedDict()
    if beatapi:
        scrape_providers = [beatapi_provider] + (["webfetch"] if in_agent_host else [])
        search_providers = [beatapi_provider] + (["websearch"] if in_agent_host else [])
        capabilities["web-scrape"] = {
            "available": True,
            "via": beatapi_provider,
            "providers": scrape_providers,
        }
        capabilities["web-search"] = {
            "available": True,
            "via": beatapi_provider,
            "providers": search_providers,
        }
        capabilities["seo-data"] = _single_provider(True, beatapi_provider)
        capabilities["social-data"] = _single_provider(True, beatapi_provider)
        capabilities["creative"] = _single_provider(True, beatapi_provider)
    else:
        if in_agent_host:
            capabilities["web-scrape"] = _single_provider(True, "webfetch")
            capabilities["web-search"] = _single_provider(True, "websearch")
        else:
            capabilities["web-scrape"] = _single_provider(False, None)
            capabilities["web-search"] = _single_provider(False, None)
        capabilities["seo-data"] = provider_cap(merged_env, SEO_DATA_PROVIDERS)
        capabilities["social-data"] = provider_cap(merged_env, SOCIAL_DATA_PROVIDERS)
        capabilities["creative"] = provider_cap(merged_env, CREATIVE_PROVIDERS)

    capabilities["esp"] = provider_cap(merged_env, ESP_PROVIDERS)
    capabilities["analytics"] = provider_cap(merged_env, ANALYTICS_PROVIDERS)
    capabilities["search-console"] = provider_cap(merged_env, GSC_PROVIDERS)
    capabilities["ads"] = provider_cap(merged_env, ADS_PROVIDERS)
    capabilities["social-api"] = provider_cap(merged_env, SOCIAL_API_PROVIDERS)
    capabilities["scheduling"] = provider_cap(merged_env, SCHEDULING_PROVIDERS)

    manifest = {
        "environment": environment,
        "env_sources": env_sources,
        "beatapi": {
            "configured": beatapi,
            "mode": beatapi_mode,
            "api_origin": beatapi_env.BEATAPI_ORIGIN,
            "mcp_url": beatapi_env.BEATAPI_MCP_URL,
            "unlocks": list(BEATAPI_TOOLSETS),
        },
        "capabilities": OrderedDict(
            (name, capabilities[name]) for name in CAPABILITY_ORDER
        ),
    }
    if inventory_brand is not None:
        manifest["brand"] = {
            "dir": str(inventory_brand),
            "exists": inventory_brand.is_dir(),
            "files": {
                filename: (inventory_brand / filename).is_file()
                for filename in BRAND_FILES
            },
        }
    return manifest


def to_markdown(manifest):
    """Render the manifest for a person without exposing any key values."""
    b_info = manifest.get("beatapi", {})
    lines = [
        "# Capability manifest, environment: {0}".format(manifest["environment"]),
        "",
        "env sources: " + ", ".join(manifest["env_sources"]),
        "BeatAPI configured: {0} (mode: {1})".format(
            "yes" if b_info.get("configured") else "no",
            b_info.get("mode", "none"),
        ),
        "",
        "| toolset | available | via | providers |",
        "|---|---|---|---|",
    ]
    for name, cap in manifest["capabilities"].items():
        providers = ", ".join(cap["providers"]) or "none"
        lines.append(
            "| {0} | {1} | {2} | {3} |".format(
                name,
                "yes" if cap["available"] else "no",
                cap["via"] or "none",
                providers,
            )
        )

    brand = manifest.get("brand")
    if brand is not None:
        lines.extend(
            [
                "",
                "## Brand files: {0}{1}".format(
                    brand["dir"], "" if brand["exists"] else " (directory missing)"
                ),
                "",
                "present: "
                + (", ".join(name for name, present in brand["files"].items() if present) or "none"),
                "absent: "
                + (", ".join(name for name, present in brand["files"].items() if not present) or "none"),
            ]
        )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="capability.py",
        description="Detect optional public toolsets and emit a value-free manifest.",
        epilog="Missing keys are reported as unavailable, not as errors.",
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="emit JSON (the default)")
    output.add_argument("--markdown", action="store_true", help="emit a Markdown table")
    parser.add_argument(
        "--brand", metavar="SLUG", help="select ./brands/SLUG for env and file checks"
    )
    parser.add_argument(
        "--brand-dir",
        nargs="?",
        const="auto",
        metavar="PATH|auto",
        help="include a brand inventory; no value resolves active brand then ./brand/",
    )
    parser.add_argument(
        "--root", default=".", metavar="DIR", help="workspace root (default: current directory)"
    )
    parser.add_argument(
        "--env-file",
        default=".env",
        metavar="PATH",
        help="workspace env file relative to --root unless absolute (default: .env)",
    )
    args = parser.parse_args(argv)

    manifest = build_manifest(
        root=args.root,
        brand=args.brand,
        brand_dir=args.brand_dir,
        env_file=args.env_file,
    )
    if args.markdown:
        print(to_markdown(manifest))
    else:
        print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
