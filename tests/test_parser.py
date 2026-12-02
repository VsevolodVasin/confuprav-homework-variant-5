"""Позитивные и отрицательные примеры синтаксиса."""

import unittest

from src.parser import parse


class ParserTests(unittest.TestCase):
    def test_comments_and_nesting(self):
        text = "C comment\nvar a (list 0. {-\nblock\n-} (list 1.25));"
        self.assertEqual(parse(text).children[0].data, "declaration")

    def test_line_endings(self):
        for newline in ("\n", "\r", "\r\n"):
            with self.subTest(newline=newline):
                tree = parse(f"C comment{newline}2.")
                self.assertEqual(tree.children[0].data, "number")
                with self.assertRaisesRegex(ValueError, "строка 2, столбец 2:"):
                    parse(f"C comment{newline} ?")

    def test_end_of_input_position(self):
        for source, position in (("var x 12.", "1, столбец 10"),
                                 ("(list 1.\n", "2, столбец 1"),
                                 ("(list\nC end", "2, столбец 6")):
            with self.subTest(source=source), self.assertRaisesRegex(
                ValueError, f"строка {position}:"
            ):
                parse(source)

    def test_invalid_inputs(self):
        for text in ("var a 1;", "var A 1.;", "{-a", "(list", "$+ 1$",
                     "var a 2.", "varname 2.;", "var a -1.;"):
            with self.subTest(text=text), self.assertRaisesRegex(
                ValueError, "строка"
            ):
                parse(text)
