"""Minimal zero-dependency JSON-RPC 2.0 MCP stdio server."""

from __future__ import annotations

import json
import os
import sys
from .tools import verify_iban, validate_ust_id, calculate_bgb193_deadline, search_sandbox_docs

TOOLS_SPEC = [
    {
        "name": "verify_iban",
        "description": "Validate IBAN structure and ISO 13616 mod-97 checksum locally.",
        "inputSchema": {
            "type": "object",
            "properties": {"iban": {"type": "string"}},
            "required": ["iban"],
        },
    },
    {
        "name": "validate_ust_id",
        "description": "Validate DACH VAT ID (DE/AT/CH USt-IdNr.) format locally.",
        "inputSchema": {
            "type": "object",
            "properties": {"ust_id": {"type": "string"}},
            "required": ["ust_id"],
        },
    },
    {
        "name": "calculate_bgb193_deadline",
        "description": "Compute statutory/contract deadlines with § 193 BGB weekend rollover.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "start_iso": {"type": "string", "description": "YYYY-MM-DD"},
                "days": {"type": "integer"},
            },
            "required": ["start_iso", "days"],
        },
    },
    {
        "name": "search_sandbox_docs",
        "description": "Search local .md/.txt/.csv/.xml/.json documents inside MCP_DACH_ROOT.",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string"}, "max_hits": {"type": "integer"}},
            "required": ["query"],
        },
    },
]


def handle_request(req: dict, sandbox_root: str | None = None) -> dict | None:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "mcp-dach-office", "version": "0.1.0"},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SPEC}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "verify_iban":
            out = verify_iban(args.get("iban", ""))
        elif name == "validate_ust_id":
            out = validate_ust_id(args.get("ust_id", ""))
        elif name == "calculate_bgb193_deadline":
            out = calculate_bgb193_deadline(args.get("start_iso", ""), int(args.get("days", 0)))
        elif name == "search_sandbox_docs":
            root = sandbox_root or os.environ.get("MCP_DACH_ROOT", os.getcwd())
            out = search_sandbox_docs(root, args.get("query", ""), int(args.get("max_hits", 20)))
        else:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]},
        }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
