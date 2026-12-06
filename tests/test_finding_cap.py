"""A pathological crontab must stay readable and bounded."""
import time

from cronlint.engine import MAX_PER_RULE, run
from cronlint.parser import parse


def _crontab(n: int) -> str:
    # n jobs, all at the same minute: every pair-overlap rule fires n times.
    lines = [f"0 0 * * * root /usr/bin/job{i}" for i in range(n)]
    return "\n".join(lines) + "\n"


def test_findings_are_capped_per_rule():
    app = parse(_crontab(400))
    report = run(app)
    per_rule = report.by_rule()
    for rule, count in per_rule.items():
        assert count <= MAX_PER_RULE + 1, (rule, count)


def test_the_suppression_is_reported_not_silent():
    app = parse(_crontab(400))
    report = run(app)
    overflows = [f for f in report.findings if "further" in f.message]
    assert overflows, "the cap hid findings without saying so"
    assert any("suppressed" in f.message for f in overflows)


def test_the_big_case_finishes_quickly():
    start = time.perf_counter()
    report = run(parse(_crontab(1500)))
    assert time.perf_counter() - start < 20, "the 1500-job case did not finish"
    assert len(report.findings) < 4000