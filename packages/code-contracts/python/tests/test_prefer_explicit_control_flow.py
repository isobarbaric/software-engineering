from __future__ import annotations

import sys
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from code_contracts import check_prefer_explicit_control_flow


class ExplicitControlFlowTests(unittest.TestCase):
    def test_reports_each_conditional_expression(self) -> None:
        for source, count in [
            ("label = a if ready else b", 1),
            ("def read(): return a if ready else b", 1),
            ("call(a if ready else b)", 1),
            ("values = [x if x else y for x in items]", 1),
            ("value = a if one else b if two else c", 2),
        ]:
            with self.subTest(source=source):
                self.assertEqual(len(check_prefer_explicit_control_flow(source)), count)

    def test_multiline_expression_location(self) -> None:
        source = "value = (\n    first if ready\n    else second\n)"
        [finding] = check_prefer_explicit_control_flow(source, path="report.py")
        self.assertEqual(finding.path, "report.py")
        self.assertEqual((finding.line, finding.column), (2, 5))
        self.assertEqual((finding.end_line, finding.end_column), (3, 16))
        self.assertIn("if/else", finding.message)

    def test_allows_guard_clauses_filters_and_explicit_branches(self) -> None:
        source = textwrap.dedent("""\
            def read(items):
                if not items:
                    return []
                if ready:
                    return [item for item in items if item.active]
                else:
                    return ["a if b else c"]
        """)
        self.assertEqual(check_prefer_explicit_control_flow(source), [])
