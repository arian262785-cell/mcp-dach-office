"""Deterministic, zero-cloud DACH business tools exposed via MCP."""

from __future__ import annotations

import re
from datetime import date, timedelta
from pathlib import Path


def verify_iban(iban: str) -> dict:
    cleaned = re.sub(r"\s+", "", (iban or "").upper())
    ok_fmt = bool(re.match(r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$", cleaned))
    if cleaned.startswith("DE") and len(cleaned) != 22:
        ok_fmt = False
    valid = False
    if ok_fmt:
        rearranged = cleaned[4:] + cleaned[:4]
        numeric = "".join(str(ord(c) - 55) if c.isalpha() else c for c in rearranged)
        valid = int(numeric) % 97 == 1
    formatted = " ".join(cleaned[i:i+4] for i in range(0, len(cleaned), 4))
    return {"valid": valid, "iban_normalized": cleaned, "iban_formatted": formatted, "country": cleaned[:2]}


def validate_ust_id(ust_id: str) -> dict:
    """Validate structural format of German (DE) and DACH (AT/CH) VAT IDs."""
    cleaned = re.sub(r"[\s.-]+", "", (ust_id or "").upper())
    patterns = {
        "DE": r"^DE[0-9]{9}$",
        "AT": r"^ATU[0-9]{8}$",
        "CH": r"^CHE[0-9]{9}(MWST|TVA|IVA)?$",
    }
    country = cleaned[:2]
    pat = patterns.get(country)
    valid = bool(pat and re.match(pat, cleaned))
    return {"valid": valid, "country": country, "normalized": cleaned}


def calculate_bgb193_deadline(start_iso: str, days: int) -> dict:
    """Calculate a deadline in days and roll Saturday/Sunday forward to Monday per § 193 BGB."""
    start = date.fromisoformat(start_iso)
    raw_end = start + timedelta(days=int(days))
    adjusted = raw_end
    shifted = False
    if adjusted.weekday() == 5:  # Saturday
        adjusted += timedelta(days=2)
        shifted = True
    elif adjusted.weekday() == 6:  # Sunday
        adjusted += timedelta(days=1)
        shifted = True
    return {
        "start_date": start.isoformat(),
        "days": int(days),
        "raw_deadline": raw_end.isoformat(),
        "effective_deadline": adjusted.isoformat(),
        "shifted_by_bgb193": shifted,
        "weekday": adjusted.strftime("%A"),
    }


def search_sandbox_docs(root_dir: str, query: str, max_hits: int = 20) -> dict:
    """Path-traversal-safe read-only text search inside a single allowed workspace folder."""
    base = Path(root_dir).resolve()
    if not base.is_dir():
        return {"error": "Root directory does not exist", "hits": []}
    q = (query or "").strip().lower()
    if not q:
        return {"error": "Empty query", "hits": []}

    hits = []
    allowed_ext = {".md", ".txt", ".csv", ".json", ".xml"}
    for path in sorted(base.rglob("*")):
        if len(hits) >= max_hits:
            break
        if not path.is_file() or path.suffix.lower() not in allowed_ext:
            continue
        resolved = path.resolve()
        try:
            resolved.relative_to(base)
        except ValueError:
            continue
        try:
            text = resolved.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            if q in line.lower():
                hits.append({
                    "file": str(resolved.relative_to(base)),
                    "line": lineno,
                    "snippet": line.strip()[:200],
                })
                if len(hits) >= max_hits:
                    break
    return {"root": str(base), "query": query, "hits": hits}
