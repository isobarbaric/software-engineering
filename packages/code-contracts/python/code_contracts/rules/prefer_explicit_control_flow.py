"""Require Python conditional expressions to use explicit statement branches."""

from __future__ import annotations

import ast

from code_contracts.diagnostics import Diagnostic

RULE_NAME = "prefer-explicit-control-flow"


def check_prefer_explicit_control_flow(
    source: str, *, path: str = "<unknown>"
) -> list[Diagnostic]:
    tree = ast.parse(source, filename=path)
    return [
        Diagnostic(
            rule=RULE_NAME,
            code="conditional-expression",
            message="Replace this conditional expression with an explicit if/else block.",
            path=path,
            line=node.lineno,
            column=node.col_offset + 1,
            end_line=node.end_lineno or node.lineno,
            end_column=(node.end_col_offset or node.col_offset) + 1,
        )
        for node in ast.walk(tree)
        if isinstance(node, ast.IfExp)
    ]
