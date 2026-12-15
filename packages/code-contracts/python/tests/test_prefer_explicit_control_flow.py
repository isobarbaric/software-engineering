from __future__ import annotations

import sys
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from code_contracts import check_prefer_explicit_control_flow


class ExplicitControlFlowTests(unittest.TestCase):
    def test_allows_straightforward_value_selection(self) -> None:
        for source in [
            "label = a if ready else b",
            "def read(): return obj.value if obj else None",
            "call(a if ready else b)",
            "values = [x if x else y for x in items]",
            "size = len(items) if items else 0",
            "handler = read if ready else reset",
            "result = build(x if x else y) if ready else None",
            "handler = (lambda: x if x else y) if ready else None",
        ]:
            with self.subTest(source=source):
                self.assertEqual(check_prefer_explicit_control_flow(source), [])

    def test_reports_procedural_and_nested_decisions(self) -> None:
        for source in [
            "save() if ready else None",
            "value = load() if ready else reset()",
            "async def read(): return await load() if ready else None",
            "value = (x := read()) if ready else None",
            "value = a if one else b if two else c",
            "value = (a if one else b) if ready else c",
            "value = a if (one if ready else two) else c",
            "value = a if ready else b or (c if enabled else d)",
            "call(a if ready else b if enabled else c)",
        ]:
            with self.subTest(source=source):
                self.assertEqual(len(check_prefer_explicit_control_flow(source)), 1)

    def test_multiline_expression_location(self) -> None:
        source = "value = (\n    first() if ready\n    else second()\n)"
        [finding] = check_prefer_explicit_control_flow(source, path="report.py")
        self.assertEqual(finding.path, "report.py")
        self.assertEqual((finding.line, finding.column), (2, 5))
        self.assertEqual((finding.end_line, finding.end_column), (3, 18))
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
