#!/usr/bin/env python3
"""Validate all VietCodex multi-marketplace MCP registry manifests and deep links."""

from __future__ import annotations

import base64
import json
import re
import sys
import urllib.parse
from pathlib import Path

MCP_URL = "https://api.vietcodex.com/mcp"
HOMEPAGE_URL = "https://api.vietcodex.com"
DOCS_PRICING_URL = "https://api.vietcodex.com/docs#pricing"
SERVER_NAME = "io.github.vietcodexcom/vietcodex-api-mcp"

REQUIRED_FILES = (
    "server.json",
    ".cursor-plugin/plugin.json",
    "mcp.json",
    ".claude-plugin/plugin.json",
    "gemini-extension.json",
    "llms-install.md",
    "skills/vietcodex-media-ocr/SKILL.md",
    "README.md",
    "LICENSE",
)

JSON_MANIFESTS = (
    "server.json",
    ".cursor-plugin/plugin.json",
    "mcp.json",
    ".claude-plugin/plugin.json",
    "gemini-extension.json",
)

MCP_TOOLS = (
    "estimate_job_cost",
    "extract_video_hardsub_srt",
    "transcribe_audio",
    "separate_audio_stems",
    "extract_pdf_tables",
    "generate_qr_art",
)

FORBIDDEN_PLACEHOLDERS = (
    "example.com",
    "example.org",
    "TODO",
    "FIXME",
    "TBD",
    "your-domain",
    "yourdomain",
    "<your-",
    "localhost",
    "127.0.0.1",
)


def _check_no_placeholders(rel_path: str, raw_text: str, errors: list[str]) -> None:
    lowered = raw_text.lower()
    for token in FORBIDDEN_PLACEHOLDERS:
        if token.lower() in lowered:
            errors.append(f"{rel_path}: contains forbidden placeholder token {token!r}")


def _collect_strings(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        out: list[str] = []
        for item in value:
            out.extend(_collect_strings(item))
        return out
    if isinstance(value, dict):
        out = []
        for val in value.values():
            out.extend(_collect_strings(val))
        return out
    return []


def validate_registry(root: Path) -> list[str]:
    errors: list[str] = []

    # 1. Required files exist
    for rel_path in REQUIRED_FILES:
        full_path = root / rel_path
        if not full_path.is_file():
            errors.append(f"Missing required file: {rel_path}")

    if errors:
        return errors

    # 2. JSON manifests parse cleanly, contain MCP_URL, and have no placeholders
    parsed_json: dict[str, dict[str, object]] = {}
    for rel_path in JSON_MANIFESTS:
        raw_text = (root / rel_path).read_text(encoding="utf-8")
        _check_no_placeholders(rel_path, raw_text, errors)
        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            errors.append(f"{rel_path}: invalid JSON ({exc})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{rel_path}: top-level JSON value must be an object")
            continue
        parsed_json[rel_path] = data
        if MCP_URL not in _collect_strings(data):
            errors.append(f"{rel_path}: missing exact MCP URL {MCP_URL!r}")

    # 3. Structural checks per manifest
    server_json = parsed_json.get("server.json")
    if server_json is not None:
        if server_json.get("name") != SERVER_NAME:
            errors.append(f"server.json: 'name' must be {SERVER_NAME!r}")
        desc = server_json.get("description")
        if not isinstance(desc, str) or not (1 <= len(desc) <= 100):
            errors.append("server.json: 'description' must be 1..100 characters per MCP Registry schema")
        remotes = server_json.get("remotes")
        if not isinstance(remotes, list) or not any(
            isinstance(r, dict)
            and r.get("type") == "streamable-http"
            and r.get("url") == MCP_URL
            for r in remotes
        ):
            errors.append(
                f"server.json: 'remotes' must include {{'type': 'streamable-http', 'url': {MCP_URL!r}}}"
            )

    cursor_plugin = parsed_json.get(".cursor-plugin/plugin.json")
    if cursor_plugin is not None:
        if cursor_plugin.get("name") != "vietcodex":
            errors.append(".cursor-plugin/plugin.json: 'name' must be 'vietcodex'")
        mcp_servers = cursor_plugin.get("mcpServers")
        if not isinstance(mcp_servers, dict) or (
            mcp_servers.get("vietcodex", {}) if isinstance(mcp_servers.get("vietcodex"), dict) else {}
        ).get("url") != MCP_URL:
            errors.append(
                f".cursor-plugin/plugin.json: 'mcpServers.vietcodex.url' must be {MCP_URL!r}"
            )

    mcp_json = parsed_json.get("mcp.json")
    if mcp_json is not None:
        mcp_servers = mcp_json.get("mcpServers")
        if not isinstance(mcp_servers, dict) or (
            mcp_servers.get("vietcodex", {}) if isinstance(mcp_servers.get("vietcodex"), dict) else {}
        ).get("url") != MCP_URL:
            errors.append(f"mcp.json: 'mcpServers.vietcodex.url' must be {MCP_URL!r}")

    claude_plugin = parsed_json.get(".claude-plugin/plugin.json")
    if claude_plugin is not None:
        if claude_plugin.get("name") != "vietcodex":
            errors.append(".claude-plugin/plugin.json: 'name' must be 'vietcodex'")
        mcp_servers = claude_plugin.get("mcpServers")
        vc_cfg = mcp_servers.get("vietcodex") if isinstance(mcp_servers, dict) else None
        if (
            not isinstance(vc_cfg, dict)
            or vc_cfg.get("url") != MCP_URL
            or vc_cfg.get("type") not in {"http", "streamable-http"}
        ):
            errors.append(
                f".claude-plugin/plugin.json: 'mcpServers.vietcodex' must specify type 'http' (or 'streamable-http') and url {MCP_URL!r}"
            )

    gemini_ext = parsed_json.get("gemini-extension.json")
    if gemini_ext is not None:
        if gemini_ext.get("name") != "vietcodex":
            errors.append("gemini-extension.json: 'name' must be 'vietcodex'")
        mcp_servers = gemini_ext.get("mcpServers")
        vc_cfg = mcp_servers.get("vietcodex") if isinstance(mcp_servers, dict) else None
        if not isinstance(vc_cfg, dict) or vc_cfg.get("httpUrl") != MCP_URL:
            errors.append(
                f"gemini-extension.json: 'mcpServers.vietcodex.httpUrl' must be {MCP_URL!r}"
            )

    # 4. README.md checks: Line 1 backlink, deep links, tools, registry link
    readme_text = (root / "README.md").read_text(encoding="utf-8")
    _check_no_placeholders("README.md", readme_text, errors)
    first_line = readme_text.splitlines()[0] if readme_text.splitlines() else ""
    if HOMEPAGE_URL not in first_line:
        errors.append(f"README.md: line 1 must contain homepage backlink {HOMEPAGE_URL!r}")

    cursor_match = re.search(
        r"cursor://anysphere\.cursor-deeplink/mcp/install\?name=vietcodex&config=([A-Za-z0-9+/=_-]+)",
        readme_text,
    )
    if not cursor_match:
        errors.append("README.md: missing Cursor 1-click install deep link")
    else:
        encoded_cfg = cursor_match.group(1)
        try:
            padded = encoded_cfg + "=" * (-len(encoded_cfg) % 4)
            decoded_bytes = base64.b64decode(padded, validate=True)
            decoded_cursor = json.loads(decoded_bytes.decode("utf-8"))
        except Exception as exc:
            errors.append(f"README.md: invalid Cursor Base64 config ({exc})")
        else:
            expected_cursor = {"url": MCP_URL}
            if decoded_cursor != expected_cursor:
                errors.append(
                    f"README.md: Cursor config decoded to {decoded_cursor!r}, expected {expected_cursor!r}"
                )

    vscode_match = re.search(
        r"vscode:mcp/install\?([^\s\)\"'>]+)",
        readme_text,
    )
    if not vscode_match:
        errors.append("README.md: missing VS Code 1-click install deep link")
    else:
        raw_query = vscode_match.group(1)
        try:
            decoded_vscode = json.loads(urllib.parse.unquote(raw_query))
        except Exception as exc:
            errors.append(f"README.md: invalid VS Code URL-encoded config ({exc})")
        else:
            expected_vscode = {"name": "vietcodex", "type": "http", "url": MCP_URL}
            if decoded_vscode != expected_vscode:
                errors.append(
                    f"README.md: VS Code config decoded to {decoded_vscode!r}, expected {expected_vscode!r}"
                )

    expected_registry_link = f"vscode:mcp/by-name/{SERVER_NAME}"
    if expected_registry_link not in readme_text:
        errors.append(f"README.md: missing VS Code registry link {expected_registry_link!r}")

    if "mcp-publisher publish" not in readme_text:
        errors.append("README.md: missing 'mcp-publisher publish' command")

    for tool_name in MCP_TOOLS:
        if tool_name not in readme_text:
            errors.append(f"README.md: missing tool documentation for {tool_name!r}")

    # 5. llms-install.md checks
    llms_install_text = (root / "llms-install.md").read_text(encoding="utf-8")
    _check_no_placeholders("llms-install.md", llms_install_text, errors)
    for required_token in (MCP_URL, "VIETCODEX_API_KEY", "estimate_job_cost", DOCS_PRICING_URL):
        if required_token not in llms_install_text:
            errors.append(f"llms-install.md: missing required reference {required_token!r}")

    # 6. Skill checks
    skill_text = (root / "skills/vietcodex-media-ocr/SKILL.md").read_text(encoding="utf-8")
    _check_no_placeholders("skills/vietcodex-media-ocr/SKILL.md", skill_text, errors)
    if not skill_text.startswith("---\n") or "name: vietcodex-media-ocr" not in skill_text:
        errors.append("skills/vietcodex-media-ocr/SKILL.md: missing YAML frontmatter with name: vietcodex-media-ocr")
    for tool_name in MCP_TOOLS:
        if tool_name not in skill_text:
            errors.append(f"skills/vietcodex-media-ocr/SKILL.md: missing tool {tool_name!r}")

    # 7. LICENSE check
    license_text = (root / "LICENSE").read_text(encoding="utf-8")
    if "MIT License" not in license_text or "Permission is hereby granted, free of charge" not in license_text:
        errors.append("LICENSE: must be a valid MIT License")

    return errors


def main() -> int:
    registry_root = Path(__file__).resolve().parent.parent
    errors = validate_registry(registry_root)
    if errors:
        print("MANIFEST VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("ALL MANIFESTS VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
