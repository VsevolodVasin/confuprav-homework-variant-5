"""Проверка трёх конфигураций через стандартные потоки CLI."""

import subprocess
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree


class ExampleTests(unittest.TestCase):
    def test_domains(self):
        cases = [("audio", ["96000", "0.25", "0.5", "1"]),
                 ("orchard", ["12", "2.5", "3"]),
                 ("graphics", ["1", "0.5", "0.25"])]
        for domain, expected in cases:
            source = Path(f"examples/{domain}.cfg").read_text(encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "src.cli"], input=source,
                capture_output=True, text=True, check=True,
            )
            root = ElementTree.fromstring(result.stdout)
            with self.subTest(domain=domain):
                self.assertEqual(result.stderr, "")
                self.assertIsNone(root.find(".//var"))
                self.assertEqual([n.text for n in root.iter("number")], expected)
