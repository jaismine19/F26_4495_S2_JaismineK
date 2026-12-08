"""Tests for the security-health score module.

Run from the repository root:
    pytest Implementation/tests/test_security_health.py -v
"""
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from app.utils import security_health  # noqa: E402


class TestSecurityHealth:
    def test_all_implemented_is_100(self):
        checks = [{"name": "a", "status": "implemented"},
                  {"name": "b", "status": "implemented"}]
        assert security_health.compute_score(checks) == 100

    def test_all_planned_is_0(self):
        checks = [{"name": "a", "status": "planned"}]
        assert security_health.compute_score(checks) == 0

    def test_mixed_score(self):
        checks = [
            {"name": "a", "status": "implemented"},
            {"name": "b", "status": "partial"},
            {"name": "c", "status": "planned"},
            {"name": "d", "status": "implemented"},
        ]
        # (1 + 0.5 + 0 + 1) / 4 = 2.5 / 4 = 62.5 -> 62 (banker's rounding)
        assert security_health.compute_score(checks) == 62

    def test_default_checks_score_in_range(self):
        score = security_health.compute_score()
        assert 0 <= score <= 100

    def test_grade_bounds(self):
        assert security_health.grade(95) == "Strong"
        assert security_health.grade(80) == "Good"
        assert security_health.grade(60) == "Fair"
        assert security_health.grade(30) == "Needs work"
