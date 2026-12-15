from __future__ import annotations

import sys
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from code_contracts import check_no_single_underscore_methods


class MethodNameTests(unittest.TestCase):
    def test_flags_class_members_including_async_and_decorated_methods(self) -> None:
        source = textwrap.dedent("""\
            class Reader:
                @staticmethod
                def _read(): pass
                @classmethod
                async def _fetch(cls): pass
                @property
                def _value(self): pass
                if enabled:
                    def _extra(self): pass
        """)
        findings = check_no_single_underscore_methods(source, path="reader.py")
        self.assertEqual([item.line for item in findings], [3, 5, 7, 9])
        self.assertEqual(findings[1].path, "reader.py")
        self.assertEqual((findings[1].column, findings[1].end_column), (5, 21))
        self.assertIn("_fetch", findings[1].message)

    def test_tracks_lexical_scope_through_local_classes_and_functions(self) -> None:
        source = textwrap.dedent("""\
            def _module_function():
                class Local:
                    def _method(self): pass
            class Reader:
                def __init__(self): self._value = 1
                def __private(self): pass
                def read(self):
                    def _local(): pass
                class Inner:
                    def _nested(self): pass
                def _outer(self): pass
        """)
        findings = check_no_single_underscore_methods(source)
        self.assertEqual([item.line for item in findings], [3, 10, 11])

    def test_preserves_explicit_overrides_without_exempting_subclasses(self) -> None:
        source = textwrap.dedent("""\
            class Reader(Base):
                @override
                def _read(self): pass
                @typing.override
                async def _fetch(self): pass
                @typing_extensions.override
                def _write(self): pass
                @other.override
                def _helper(self): pass
        """)
        findings = check_no_single_underscore_methods(source)
        self.assertEqual([item.line for item in findings], [9])

    def test_preserves_abstract_methods_and_enum_hooks(self) -> None:
        source = textwrap.dedent("""\
            class Base:
                @abstractmethod
                def _read(self): pass
                @property
                @abc.abstractmethod
                def _value(self): pass
            class Color(Enum):
                @classmethod
                def _missing_(cls, value): pass
                def _generate_next_value_(name, start, count, last): pass
                def _helper_(self): pass
        """)
        findings = check_no_single_underscore_methods(source)
        self.assertEqual([item.line for item in findings], [11])
