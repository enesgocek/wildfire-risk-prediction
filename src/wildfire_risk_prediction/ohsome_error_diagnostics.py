"""Allowlisted error categories and numeric quota fields; never retain error text."""

import json
import re


def safe_error_metadata(error):
    try:
        body = error.read(4097)
    except (OSError, TimeoutError):
        body = b""
    text = body[:4096].decode("utf-8", errors="replace").lower()
    signals = []
    patterns = {
        "quota_exceeded": ["quota exceeded", "quotaexceeded"],
        "rate_limit_exceeded": ["rate limit exceeded", "ratelimitexceeded"],
        "access_disallowed": [
            "access disallowed",
            "access has been disallowed",
            "access to this api has been disallowed",
        ],
        "invalid_key": ["invalid api key", "invalid token", "api key not found", "key not found"],
        "expired_or_revoked": ["key expired", "token expired", "key revoked", "key disabled"],
    }
    for label, phrases in patterns.items():
        if any(phrase in text for phrase in phrases):
            signals.append(label)
    numeric_code = None
    try:
        parsed = json.loads(body[:4096])
        if isinstance(parsed, dict) and isinstance(parsed.get("error"), dict):
            candidate = parsed["error"].get("code")
            if type(candidate) is int:
                numeric_code = candidate
    except (ValueError, TypeError):
        pass
    headers = error.headers or {}
    quota = {}
    for name in ("x-ratelimit-remaining", "x-ratelimit-reset", "x-ratelimit-limit", "retry-after"):
        value = headers.get(name)
        if isinstance(value, str) and re.fullmatch(r"\d{1,12}", value):
            quota[name] = int(value)
    return {
        "http_status": int(error.code),
        "message_category_signals": signals,
        "provider_numeric_error_code": numeric_code,
        "numeric_quota_headers": quota,
        "error_text_or_key_persisted": False,
        "unclassified": not signals,
        "error_body_read_limit_bytes": 4096,
        "error_body_exceeded_prefix": len(body) > 4096,
        "signals_are_not_independent_proof_of_cause": True,
    }
