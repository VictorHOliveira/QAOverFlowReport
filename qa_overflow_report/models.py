from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TestCase:
    name: str
    classname: str = ""
    suite_name: str = ""
    status: str = "PASS"
    time: float = 0.0
    message: str = ""
    timestamp: str = ""
    tags: list[str] = field(default_factory=list)

    @property
    def is_passed(self) -> bool:
        return self.status.upper() == "PASS"

    @property
    def is_failed(self) -> bool:
        return self.status.upper() in ("FAIL", "FAILED", "ERROR")

    @property
    def is_skipped(self) -> bool:
        return self.status.upper() == "SKIPPED"


@dataclass
class TestSuite:
    name: str
    tests: int = 0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    errors: int = 0
    time: float = 0.0
    timestamp: str = ""
    test_cases: list[TestCase] = field(default_factory=list)

    @property
    def status(self) -> str:
        if self.failed > 0 or self.errors > 0:
            return "FAIL"
        if self.tests == 0:
            return "EMPTY"
        return "PASS"

    @property
    def total(self) -> int:
        return self.tests


@dataclass
class TestReport:
    total_tests: int = 0
    total_passed: int = 0
    total_failed: int = 0
    total_skipped: int = 0
    total_errors: int = 0
    total_time: float = 0.0
    start_time: str = ""
    end_time: str = ""
    suites: list[TestSuite] = field(default_factory=list)

    @property
    def pass_rate(self) -> float:
        if self.total_tests == 0:
            return 0.0
        return round((self.total_passed / self.total_tests) * 100, 1)

    def compute_totals(self) -> None:
        self.total_tests = sum(s.tests for s in self.suites)
        self.total_passed = sum(s.passed for s in self.suites)
        self.total_failed = sum(s.failed for s in self.suites)
        self.total_skipped = sum(s.skipped for s in self.suites)
        self.total_errors = sum(s.errors for s in self.suites)
        self.total_time = max(s.time for s in self.suites) if self.suites else 0.0

    def merge(self, other: TestReport) -> None:
        self.suites.extend(other.suites)
        self.compute_totals()

    def all_test_cases(self) -> list[TestCase]:
        cases = []
        for suite in self.suites:
            cases.extend(suite.test_cases)
        return cases
