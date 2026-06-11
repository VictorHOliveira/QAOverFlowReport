from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from ..models import TestReport


class BaseParser(ABC):
    @abstractmethod
    def parse(self, path: Path) -> TestReport:
        ...

    @classmethod
    def detect(cls, path: Path) -> type[BaseParser]:
        from .junit import JUnitParser
        from .robot import RobotParser

        content = path.read_text(encoding="utf-8", errors="replace")
        stripped = content.lstrip()

        if stripped.startswith("<?xml"):
            import re
            match = re.match(r'<[?]xml[^>]*>[^<]*<(robot|testsuites|testsuite)\b', stripped, re.DOTALL)
            if match:
                root_tag = match.group(1)
                if root_tag == "robot":
                    return RobotParser
                return JUnitParser

        if "<robot" in stripped[:500]:
            return RobotParser
        if "<testsuites" in stripped[:500] or "<testsuite" in stripped[:500]:
            return JUnitParser

        return JUnitParser

    @staticmethod
    def find_xml_files(paths: list[str]) -> list[Path]:
        """Expand paths: files directly, directories scanned for *.xml."""
        result: list[Path] = []
        for p in paths:
            pp = Path(p)
            if pp.is_dir():
                result.extend(sorted(pp.rglob("*.xml")))
            elif pp.is_file():
                result.append(pp)
        return result
