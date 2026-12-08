"""Security health score for the Security Health page.

A small, testable module: a fixed list of security checks (mirroring the
threat-model controls) with a status, and a function that turns them into a
0-100 score. The page also pulls live numbers from the audit log.
"""

CHECKS = [
    {
        "name": "Password hashing (PBKDF2-HMAC-SHA256)",
        "status": "implemented",
        "detail": "200,000 iterations, per-user salt",
    },
    {
        "name": "Role-based access control",
        "status": "implemented",
        "detail": "Administrator / Analyst / Data Entry",
    },
    {
        "name": "Login attempt limiting",
        "status": "implemented",
        "detail": "5 tries, then a 60-second lockout",
    },
    {
        "name": "Session hardening",
        "status": "implemented",
        "detail": "fresh session id per login, 30-minute expiry",
    },
    {
        "name": "Input validation & XSS sanitization",
        "status": "implemented",
        "detail": "allow-lists, date/hour checks, markup stripping",
    },
    {
        "name": "Parameterized SQL queries",
        "status": "implemented",
        "detail": "no string-built SQL anywhere",
    },
    {
        "name": "Append-only audit log",
        "status": "implemented",
        "detail": "JSONL, tamper-evident",
    },
    {
        "name": "Dependency scanning",
        "status": "implemented",
        "detail": "pip-audit: 0 known vulnerabilities",
    },
    {
        "name": "Password policy (self-service change)",
        "status": "partial",
        "detail": "rules defined and tested; no change-password UI yet",
    },
    {
        "name": "Rate limiting / DoS protection",
        "status": "planned",
        "detail": "the demo app runs on a small local instance",
    },
]

STATUS_SCORE = {"implemented": 1.0, "partial": 0.5, "planned": 0.0}
STATUS_LABEL = {"implemented": "Implemented", "partial": "Partial", "planned": "Planned"}
STATUS_COLOR = {"implemented": "#2e7d32", "partial": "#ef6c00", "planned": "#9e9e9e"}


def compute_score(checks=None) -> int:
    """Turn a list of checks into a 0-100 score (implemented=1, partial=0.5)."""
    checks = checks if checks is not None else CHECKS
    if not checks:
        return 0
    total = sum(STATUS_SCORE[c["status"]] for c in checks)
    return round(total / len(checks) * 100)


def grade(score: int) -> str:
    """Plain-English grade for a score."""
    if score >= 90:
        return "Strong"
    if score >= 75:
        return "Good"
    if score >= 50:
        return "Fair"
    return "Needs work"
