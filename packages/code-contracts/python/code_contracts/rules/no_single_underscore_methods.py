"""Check method visibility without treating local functions as methods."""

from __future__ import annotations

import ast

from code_contracts.diagnostics import Diagnostic

RULE_NAME = "no-single-underscore-methods"


INTERFACE_DECORATORS = {
    "override", "typing.override", "typing_extensions.override",
    "abstractmethod", "abc.abstractmethod",
}


def declares_interface(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    if node.name in {"_missing_", "_generate_next_value_"}:
        return True
    return any(
        ast.unparse(decorator) in INTERFACE_DECORATORS
        for decorator in node.decorator_list
        if isinstance(decorator, (ast.Name, ast.Attribute))
    )


class MethodNameChecker(ast.NodeVisitor):
    def __init__(self, path: str) -> None:
        self.path = path
        self.in_class = False
        self.diagnostics: list[Diagnostic] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        outer = self.in_class
        self.in_class = True
        self.generic_visit(node)
        self.in_class = outer

    def visit_FunctionDef(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        if (
            self.in_class
            and node.name.startswith("_")
            and not node.name.startswith("__")
            and not declares_interface(node)
        ):
            if isinstance(node, ast.AsyncFunctionDef):
                prefix = "async def "
            else:
                prefix = "def "
            self.diagnostics.append(Diagnostic(
                rule=RULE_NAME,
                code="single-underscore-method",
                message=(
                    f"Method '{node.name}' uses a single leading underscore. "
                    "Use a public name or two leading underscores for a private helper. "
                    "Mark an inherited override with @override."
                ),
                path=self.path,
                line=node.lineno,
                column=node.col_offset + 1,
                end_line=node.lineno,
                end_column=node.col_offset + len(prefix) + len(node.name) + 1,
            ))
        outer = self.in_class
        self.in_class = False
        self.generic_visit(node)
        self.in_class = outer

    visit_AsyncFunctionDef = visit_FunctionDef


def check_no_single_underscore_methods(
    source: str, *, path: str = "<unknown>"
) -> list[Diagnostic]:
    checker = MethodNameChecker(path)
    checker.visit(ast.parse(source, filename=path))
    return checker.diagnostics
