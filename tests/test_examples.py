"""Проверка трёх конфигураций через стандартные потоки CLI."""

import subprocess
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree


class ExampleTests(unittest.TestCase):
    def test_domains(self):
        for domain in ("audio", "orchard", "graphics"):
            with self.subTest(domain=domain):
                path = Path(f"examples/{domain}.cfg")
                source = path.read_text(encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, "-m", "src.cli"], input=source,
                    capture_output=True, text=True, check=True,
                )
                expected = ElementTree.canonicalize(
                    from_file=f"{domain}.xml", strip_text=True
                )
                actual = ElementTree.canonicalize(
                    result.stdout, strip_text=True
                )
                self.assertEqual(result.stderr, "")
                self.assertEqual(actual, expected)
