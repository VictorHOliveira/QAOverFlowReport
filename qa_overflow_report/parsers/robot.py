from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional

from ..models import TestCase, TestReport, TestSuite
from .base import BaseParser


class RobotParser(BaseParser):
    def parse(self, path: Path) -> TestReport:
        tree = ET.parse(path)
        root = tree.getroot()

        report = TestReport()

        generated = root.get("generated", "")
        if generated:
            report.start_time = generated

        for suite_elem in root.findall("suite"):
            suite = self._parse_suite(suite_elem)
            report.suites.append(suite)

        report.compute_totals()
        self._resolve_timestamps(report)
        return report

    def _parse_suite(self, elem: ET.Element, parent_name: str = "") -> TestSuite:
        name = elem.get("name", "Unknown Suite")
        if parent_name:
            full_name = f"{parent_name}.{name}"
        else:
            full_name = name

        source = elem.get("source", "")

        suite = TestSuite(name=full_name)

        for child_suite in elem.findall("suite"):
            child = self._parse_suite(child_suite, full_name)
            suite.test_cases.extend(child.test_cases)

        for test_elem in elem.findall("test"):
            tc = self._parse_test(test_elem, full_name)
            suite.test_cases.append(tc)

        suite.tests = len(suite.test_cases)
        suite.passed = sum(1 for t in suite.test_cases if t.is_passed)
        suite.failed = sum(1 for t in suite.test_cases if t.is_failed)
        suite.skipped = sum(1 for t in suite.test_cases if t.is_skipped)
        suite.time = sum(t.time for t in suite.test_cases)

        return suite

    def _parse_test(self, elem: ET.Element, suite_name: str) -> TestCase:
        name = elem.get("name", "Unknown Test")

        status_elem = elem.find("status")
        status = "PASS"
        elapsed = 0.0
        message = ""
        timestamp = ""

        if status_elem is not None:
            raw = status_elem.get("status", "PASS").upper()
            status_map = {
                "PASS": "PASS",
                "FAIL": "FAIL",
                "FAILED": "FAIL",
                "SKIP": "SKIPPED",
                "SKIPPED": "SKIPPED",
                "ERROR": "ERROR",
            }
            status = status_map.get(raw, raw)
            elapsed_str = status_elem.get("elapsed", "") or status_elem.get("time", "0")
            try:
                elapsed = float(elapsed_str) / 1000.0
            except ValueError:
                try:
                    elapsed = float(elapsed_str)
                except ValueError:
                    elapsed = 0.0
            message = status_elem.text or ""
            timestamp = status_elem.get("starttime", "") or status_elem.get("endtime", "")

        msg_texts: list[str] = []
        if message.strip():
            msg_texts.append(message.strip())

        for msg in elem.findall("msg"):
            txt = (msg.text or "").strip()
            if txt:
                msg_texts.append(txt)

        if status == "FAIL":
            tags = self._parse_tags(elem)
            failed_kws = self._find_failed_keywords(elem)
            if failed_kws:
                msg_texts.append("Failed keywords: " + ", ".join(failed_kws))

        return TestCase(
            name=name,
            classname=suite_name,
            suite_name=suite_name,
            status=status,
            time=elapsed,
            message="\n".join(msg_texts).strip() if msg_texts else "",
            timestamp=timestamp,
            tags=self._parse_tags(elem),
        )

    def _parse_tags(self, elem: ET.Element) -> list[str]:
        tags_elem = elem.find("tags")
        if tags_elem is None:
            return []
        return [t.text or "" for t in tags_elem.findall("tag") if t.text]

    def _find_failed_keywords(self, elem: ET.Element) -> list[str]:
        failed: list[str] = []
        for kw in elem.findall("kw"):
            kw_name = kw.get("name", "")
            kw_status = kw.find("status")
            if kw_status is not None:
                kw_stat = kw_status.get("status", "PASS").upper()
                if kw_stat in ("FAIL", "FAILED"):
                    failed.append(kw_name)
            for child_kw in kw.findall("kw"):
                child_name = child_kw.get("name", "")
                child_status = child_kw.find("status")
                if child_status is not None:
                    child_stat = child_status.get("status", "PASS").upper()
                    if child_stat in ("FAIL", "FAILED"):
                        kw_full = f"{kw_name}.{child_name}" if kw_name else child_name
                        if kw_full not in failed:
                            failed.append(kw_full)
        return failed

    def _resolve_timestamps(self, report: TestReport) -> None:
        timestamps = [
            tc.timestamp for tc in report.all_test_cases() if tc.timestamp
        ]
        if timestamps:
            timestamps.sort()
            report.start_time = timestamps[0]
            report.end_time = timestamps[-1]
