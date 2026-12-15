"""Keep simple value selection inline and make procedural branches explicit."""

from __future__ import annotations

import ast

from code_contracts.diagnostics import Diagnostic

RULE_NAME = "prefer-explicit-control-flow"


def contains_decision(expression: ast.expr) -> bool:
    # Boolean wrappers can hide a chain. Call arguments and lambda bodies
    # introduce separate decisions and are checked on their own.
    if isinstance(expression, ast.BoolOp):
        return any(contains_decision(value) for value in expression.values)
    if isinstance(expression, ast.UnaryOp):
        return contains_decision(expression.operand)
    return isinstance(expression, ast.IfExp)


def needs_branches(node: ast.IfExp) -> bool:
    if any(contains_decision(part) for part in (node.test, node.body, node.orelse)):
        return True
    effects = (ast.Await, ast.Yield, ast.YieldFrom, ast.NamedExpr)
    if isinstance(node.body, effects) or isinstance(node.orelse, effects):
        return True
    return isinstance(node.body, ast.Call) and isinstance(node.orelse, ast.Call)


def check_prefer_explicit_control_flow(
    source: str, *, path: str = "<unknown>"
) -> list[Diagnostic]:
    tree = ast.parse(source, filename=path)
    standalone = {
        statement.value for statement in ast.walk(tree) if isinstance(statement, ast.Expr)
    }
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
        if isinstance(node, ast.IfExp) and (node in standalone or needs_branches(node))
    ]
