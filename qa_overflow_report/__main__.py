from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .generator import ReportGenerator
from .models import TestReport
from .parsers.base import BaseParser


class Color:
    cyan = "\033[36m"
    yellow = "\033[33m"
    green = "\033[32m"
    red = "\033[31m"
    bold = "\033[1m"
    dim = "\033[2m"
    reset = "\033[0m"

    @classmethod
    def ok(cls, text: str) -> str:
        return f"{cls.green}{cls.bold}{text}{cls.reset}"

    @classmethod
    def info(cls, text: str) -> str:
        return f"{cls.cyan}{text}{cls.reset}"

    @classmethod
    def warn(cls, text: str) -> str:
        return f"{cls.yellow}{text}{cls.reset}"

    @classmethod
    def err(cls, text: str) -> str:
        return f"{cls.red}{cls.bold}{text}{cls.reset}"

    @classmethod
    def pass_rate_color(cls, rate: float) -> str:
        if rate >= 90:
            return f"{cls.green}{cls.bold}{rate}%{cls.reset}"
        elif rate >= 50:
            return f"{cls.yellow}{cls.bold}{rate}%{cls.reset}"
        else:
            return f"{cls.red}{cls.bold}{rate}%{cls.reset}"


def _enable_ansi() -> None:
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


def main() -> None:
    _enable_ansi()
    parser = argparse.ArgumentParser(
        prog="qa-overflow-report",
        description="Generate interactive HTML test reports from JUnit XML or Robot Framework output.xml",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m qa_overflow_report results.xml -o report.html
  python -m qa_overflow_report ./reports/ -o report.html
  python -m qa_overflow_report report1.xml report2.xml -o report.html
  python -m qa_overflow_report output.xml --type robot -o report.html
        """,
    )
    parser.add_argument("input", nargs="+", help="XML file(s) or directory(ies) to scan")
    parser.add_argument("-o", "--output", default="qa_overflow_report.html", help="Output HTML file (default: qa_overflow_report.html)")
    parser.add_argument("-t", "--type", choices=["auto", "junit", "robot"], default="auto", help="Force parser type (default: auto-detect)")
    parser.add_argument("--open", action="store_true", help="Open the report in default browser after generation")

    args = parser.parse_args()

    files = BaseParser.find_xml_files(args.input)

    if not files:
        print(f"{Color.err('Error:')} No XML files found in specified paths", file=sys.stderr)
        sys.exit(1)

    print(f"{Color.info('>>>')} Found {Color.bold}{len(files)}{Color.reset} XML file(s) to process")

    combined_report = TestReport()
    input_paths: list[str] = []

    for file_path in files:
        try:
            if args.type == "auto":
                parser_cls = BaseParser.detect(file_path)
            elif args.type == "junit":
                from .parsers.junit import JUnitParser
                parser_cls = JUnitParser
            elif args.type == "robot":
                from .parsers.robot import RobotParser
                parser_cls = RobotParser
            else:
                parser_cls = BaseParser.detect(file_path)

            parser_type_name = parser_cls.__name__.replace("Parser", "")
            print(f"  {Color.warn('->')} Parsing: {file_path} ({Color.cyan}{parser_type_name}{Color.reset})")

            instance = parser_cls()
            report = instance.parse(file_path)
            combined_report.merge(report)
            input_paths.append(str(file_path))
        except Exception as e:
            print(f"  {Color.err('!!!')} Error parsing {file_path}: {e}", file=sys.stderr)

    if combined_report.total_tests == 0:
        print(f"{Color.err('Error:')} No test data could be parsed from the provided files", file=sys.stderr)
        sys.exit(1)

    print(f"{Color.info('>>>')} Generating report: {Color.bold}{args.output}{Color.reset}")
    generator = ReportGenerator(combined_report, input_files=input_paths)
    generator.generate(args.output)

    abs_path = str(Path(args.output).resolve())
    print(f"{Color.ok('OK')} Report generated: {Color.ok(abs_path)}")
    print(f"  {Color.bold}Total:{Color.reset} {combined_report.total_tests} tests, "
          f"{Color.green}Passed: {combined_report.total_passed}{Color.reset}, "
          f"{Color.red}Failed: {combined_report.total_failed}{Color.reset}, "
          f"{Color.yellow}Skipped: {combined_report.total_skipped}{Color.reset}, "
          f"Pass rate: {Color.pass_rate_color(combined_report.pass_rate)}")

    if args.open:
        import webbrowser
        webbrowser.open(f"file://{abs_path}")


if __name__ == "__main__":
    main()
