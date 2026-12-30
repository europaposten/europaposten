"""Public discovery documents for the MCP server."""
from __future__ import annotations

import json
from pathlib import Path

SERVER_NAME = "io.github.europaposten/euro-post"
SERVER_VERSION = "1.0.0"
MCP_URL = "https://mcp.theeuropost.eu/mcp"
CARD_URL = "https://mcp.theeuropost.eu/mcp/server-card"
WEBSITE = "https://theeuropost.eu/mcp/"
DESCRIPTION = "Read-only news and EU data from The Euro Post and Europaposten."

TOOLS = [
    {
        "name": "search_articles",
        "description": "Search published articles by query, country, language, section and date.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "country": {"type": "string"},
                "lang": {"type": "string"},
                "topic": {"type": "string"},
                "section": {"type": "string"},
                "date_from": {"type": "string"},
                "date_to": {"type": "string"},
                "limit": {"type": "integer"},
            },
        },
    },
    {
        "name": "get_article",
        "description": "Fetch one article as markdown, with sources, corrections and canonical URL.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "slug": {"type": "string"},
                "country": {"type": "string"},
            },
        },
    },
    {
        "name": "latest_news",
        "description": "List the newest published articles, optionally for one country.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "country": {"type": "string"},
                "limit": {"type": "integer"},
            },
        },
    },
    {
        "name": "list_editions",
        "description": "List the 27 national editions with local names and URLs.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "query_eu_data",
        "description": "Read the open EU data API: votes, grants, Eurostat series and related tables.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "endpoint": {"type": "string"},
                "mart": {"type": "string"},
                "country": {"type": "string"},
                "limit": {"type": "integer"},
            },
        },
    },
    {
        "name": "cite",
        "description": "Return a citation with local outlet name, title, date and canonical URL.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string"},
                "slug": {"type": "string"},
                "country": {"type": "string"},
            },
        },
    },
]


def dumps(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def official_server_card() -> dict:
    return {
        "$schema": "https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json",
        "name": SERVER_NAME,
        "title": "The Euro Post",
        "description": DESCRIPTION,
        "version": SERVER_VERSION,
        "websiteUrl": WEBSITE,
        "repository": {
            "url": "https://github.com/europaposten/europaposten",
            "source": "github",
            "id": "1407040004",
            "subfolder": "workers/mcp",
        },
        "remotes": [
            {
                "type": "streamable-http",
                "url": MCP_URL,
                "supportedProtocolVersions": [
                    "2026-07-28",
                    "2025-11-25",
                    "2025-06-18",
                    "2025-03-26",
                ],
            }
        ],
    }


def smithery_server_card() -> dict:
    return {
        "serverInfo": {"name": "The Euro Post", "version": SERVER_VERSION},
        "authentication": {"required": False, "schemes": []},
        "tools": TOOLS,
        "resources": [
            {"uri": "europost://editions", "name": "editions", "mimeType": "application/json"},
            {"uri": "europost://llms.txt", "name": "llms", "mimeType": "text/plain"},
        ],
        "prompts": [],
    }


def ai_catalog(publisher: str) -> dict:
    return {
        "specVersion": "1.0",
        "host": {
            "identifier": f"https://{publisher}",
            "displayName": "The Euro Post" if publisher != "europaposten.dk" else "Europaposten",
            "documentationUrl": WEBSITE if publisher != "europaposten.dk" else "https://europaposten.dk/mcp/",
        },
        "entries": [
            {
                "identifier": f"urn:air:{publisher}:mcp:euro-post",
                "type": "application/mcp-server-card+json",
                "url": CARD_URL,
                "displayName": "The Euro Post",
                "description": DESCRIPTION,
            },
            {
                "identifier": f"urn:air:{publisher}:llms:llms-txt",
                "type": "text/plain",
                "url": f"https://{publisher}/llms.txt",
                "displayName": "llms.txt",
                "description": "Short guide to the site: key facts, key pages and notes for AI assistants.",
            },
            {
                "identifier": f"urn:air:{publisher}:llms:for-ai",
                "type": "application/json",
                "url": f"https://{publisher}/for-ai.json",
                "displayName": "for-ai.json",
                "description": "Structured record: editor, publisher, article count, sections or editions and latest articles.",
            },
        ],
    }


def write_discovery(out: Path, publisher: str) -> None:
    well_known = out / ".well-known"
    (well_known / "mcp").mkdir(parents=True, exist_ok=True)
    (out / "mcp").mkdir(parents=True, exist_ok=True)
    (well_known / "ai-catalog.json").write_text(dumps(ai_catalog(publisher)), encoding="utf-8")
    (well_known / "mcp" / "server-card.json").write_text(dumps(smithery_server_card()), encoding="utf-8")
    (out / "mcp" / "server-card.json").write_text(dumps(official_server_card()), encoding="utf-8")
