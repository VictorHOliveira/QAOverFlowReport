from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .generator import ReportGenerator
from .models import TestReport
from .parsers.base import BaseParser


def main() -> None:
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
        print(f"Error: No XML files found in specified paths", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(files)} XML file(s) to process")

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
            print(f"  Parsing: {file_path} ({parser_type_name})")

            instance = parser_cls()
            report = instance.parse(file_path)
            combined_report.merge(report)
            input_paths.append(str(file_path))
        except Exception as e:
            print(f"  Error parsing {file_path}: {e}", file=sys.stderr)

    if combined_report.total_tests == 0:
        print("Error: No test data could be parsed from the provided files", file=sys.stderr)
        sys.exit(1)

    print(f"Generating report: {args.output}")
    generator = ReportGenerator(combined_report, input_files=input_paths)
    generator.generate(args.output)

    abs_path = str(Path(args.output).resolve())
    print(f"Report generated: {abs_path}")
    print(f"  Total: {combined_report.total_tests} tests, "
          f"Passed: {combined_report.total_passed}, "
          f"Failed: {combined_report.total_failed}, "
          f"Skipped: {combined_report.total_skipped}, "
          f"Pass rate: {combined_report.pass_rate}%")

    if args.open:
        import webbrowser
        webbrowser.open(f"file://{abs_path}")


if __name__ == "__main__":
    main()
