# mcp-dach-office

**Zero-dependency local Model Context Protocol (MCP) stdio server for deterministic DACH business workflows.**

Built for teams integrating AI agents with sensitive German/DACH office data — 100 % offline, zero third-party packages, strict sandbox boundaries.

## Tools Included
- `verify_iban`: ISO 13616 mod-97 IBAN verification & formatting.
- `validate_ust_id`: Structural validation for German (`DE`), Austrian (`AT`), and Swiss (`CH`) VAT IDs.
- `calculate_bgb193_deadline`: Deterministic legal/payment deadline calculation with **§ 193 BGB** weekend rollover.
- `search_sandbox_docs`: Path-traversal-safe read-only document search inside `MCP_DACH_ROOT`.

## Quickstart
```bash
pip install -e .
MCP_DACH_ROOT=./docs mcp-dach-office
```

## Run Tests
```bash
python3 -m unittest discover -s tests -v
```

---
Built by **Arian Abdi · Ariila (Mannheim)** — Custom MCP Servers, On-Premise AI & DACH Process Automation.
Contact: `ariila262785@gmail.com` · `+49 621 43786527`
