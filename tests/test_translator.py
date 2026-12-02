"""Проверки вычислений, представления XML и диагностики CLI."""

import subprocess
import sys
import unittest
from decimal import localcontext
from xml.etree import ElementTree

from src.translator import translate


class TranslatorTests(unittest.TestCase):
    def test_declarations_only(self):
        source = (
            "var side 256.; var pixels $pow side 2$; "
            "var levels (list 1. 0.5 0.25);"
        )
        self.assertEqual(translate(source), "<config />")

    def test_nested_operations(self):
        text = "var x 2.; var y $+ x 1$; (list (list $pow y 2$) $- 1 3$)"
        root = ElementTree.fromstring(translate(text))
        values = [n.text for n in root.iter("number")]
        self.assertEqual(values, ["9", "-2"])
        self.assertIsNotNone(root.find("./list/list/number"))

    def test_declaration_after_output(self):
        for value in ("1.", "(list 1.)", "$+ 1 0$"):
            with self.subTest(value=value):
                source = (
                    f"{value} var var 2.; var variable 3.; "
                    "$+ variable var$"
                )
                root = ElementTree.fromstring(translate(source))
                numbers = [n.text for n in root.iter("number")]
                self.assertEqual(numbers, ["1", "5"])

    def test_decimal_context_is_independent(self):
        with localcontext() as context:
            context.prec = 2
            self.assertIn("<number>123</number>", translate("$+ 123 0$"))

    def test_decimal(self):
        self.assertIn("<number>0.3</number>", translate("$+ 0.1 0.2$"))

    def test_empty_list_and_comments(self):
        self.assertEqual(translate("C x\n(list {-x-})"), translate("(list)"))
        root = ElementTree.fromstring(translate("(list)"))
        self.assertIsNotNone(root.find("list"))

    def test_errors(self):
        for source in ("$+ x 1$", "var x 1.; var x 2.;", "$+ (list) 1$",
                       "$pow 0 0$", "var z .;", "1. var y $+ x 1$; var x 2.;",
                       "var xs (list 1.); $+ xs 1$"):
            result = subprocess.run(
                [sys.executable, "-m", "src.cli"], input=source,
                capture_output=True, text=True, check=False,
            )
            with self.subTest(source=source):
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("Ошибка", result.stderr)
