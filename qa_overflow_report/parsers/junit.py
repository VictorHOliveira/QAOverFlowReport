from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from ..models import TestCase, TestReport, TestSuite
from .base import BaseParser


class JUnitParser(BaseParser):
    NAMESPACES = {
        "ns": "urn:model.allure.qatools.yourkit.com"
    }

    def parse(self, path: Path) -> TestReport:
        tree = ET.parse(path)
        root = tree.getroot()

        report = TestReport()

        if root.tag == "testsuites":
            report.start_time = root.get("timestamp", "")
            for suite_elem in root.findall("testsuite"):
                suite = self._parse_suite(suite_elem)
                report.suites.append(suite)
        elif root.tag == "testsuite":
            suite = self._parse_suite(root)
            report.suites.append(suite)

        report.compute_totals()

        timestamps = [
            s.timestamp for s in report.suites if s.timestamp
        ]
        if timestamps:
            timestamps.sort()
            report.start_time = timestamps[0]
            report.end_time = timestamps[-1]

        return report

    def _parse_suite(self, elem: ET.Element) -> TestSuite:
        name = elem.get("name", "Unknown Suite")
        tests = int(elem.get("tests", 0))
        failures = int(elem.get("failures", 0))
        errors = int(elem.get("errors", 0))
        skipped = int(elem.get("skipped", 0))
        time = float(elem.get("time", 0) or 0)
        timestamp = elem.get("timestamp", "")

        passed = tests - failures - errors - skipped

        suite = TestSuite(
            name=name,
            tests=tests,
            passed=passed,
            failed=failures + errors,
            skipped=skipped,
            errors=errors,
            time=time,
            timestamp=timestamp,
        )

        for tc_elem in elem.findall("testcase"):
            tc = self._parse_testcase(tc_elem, suite.name)
            suite.test_cases.append(tc)

        for child_suite in elem.findall("testsuite"):
            child = self._parse_suite(child_suite)
            suite.test_cases.extend(child.test_cases)
            suite.passed += child.passed
            suite.failed += child.failed
            suite.skipped += child.skipped
            suite.errors += child.errors
            suite.tests += child.tests

        return suite

    def _parse_testcase(self, elem: ET.Element, suite_name: str) -> TestCase:
        name = elem.get("name", "Unknown Test")
        classname = elem.get("classname", "")
        time = float(elem.get("time", 0) or 0)

        status = "PASS"
        message = ""

        failure = elem.find("failure")
        error = elem.find("error")
        skipped = elem.find("skipped")

        if failure is not None:
            status = "FAIL"
            message = failure.get("message", "") or failure.text or ""
            if not message.strip():
                message = failure.get("type", "AssertionError")
        elif error is not None:
            status = "ERROR"
            message = error.get("message", "") or error.text or ""
            if not message.strip():
                message = error.get("type", "Error")
        elif skipped is not None:
            status = "SKIPPED"
            message = skipped.get("message", "") or ""

        system_out = elem.find("system-out")
        system_err = elem.find("system-err")

        if not message and status in ("FAIL", "ERROR"):
            if system_err is not None and system_err.text:
                message = system_err.text[:2000]

        return TestCase(
            name=name,
            classname=classname,
            suite_name=suite_name,
            status=status,
            time=time,
            message=message.strip(),
            timestamp="",
        )
