import unittest

from monitoring.parsers.cpu_parser import CPUParser
from monitoring.models.hardware import CPUInfo


class TestCPUParser(unittest.TestCase):
    """Vérifie l'extraction des informations du processeur."""

    def setUp(self):
        """Initialise un parser avant chaque test."""
        self.parser = CPUParser()

    def test_parse_valid_cpu(self):
        """Vérifie l'extraction des informations CPU."""

        content = """
processor   : 0
model name  : Intel Core i5
cpu MHz     : 2500.000
cache size  : 12288 KB
physical id : 0
core id     : 0

processor   : 1
model name  : Intel Core i5
cpu MHz     : 2500.000
cache size  : 12288 KB
physical id : 0
core id     : 1
"""

        result = self.parser.parse(content)

        self.assertIsInstance(result, CPUInfo)

        self.assertEqual(result.model, "Intel Core i5")
        self.assertEqual(result.physical_cores, 2)
        self.assertEqual(result.cache_size, "12288 KB")

        self.assertEqual(result.frequencies_mhz, [2500.0, 2500.0])

    def test_multiple_logical_processors_same_core(self):
        """Vérifie qu'un cœur physique n'est pas compté plusieurs fois."""

        content = """
processor   : 0
physical id : 0
core id     : 0

processor   : 1
physical id : 0
core id     : 0

processor   : 2
physical id : 0
core id     : 1
"""

        result = self.parser.parse(content)

        # Deux couples distincts correspondent à deux cœurs physiques.
        self.assertEqual(result.physical_cores, 2)

    def test_multiple_physical_processors(self):
        """Vérifie le comptage des cœurs sur plusieurs processeurs physiques."""

        content = """
processor   : 0
physical id : 0
core id     : 0

processor   : 1
physical id : 0
core id     : 1

processor   : 2
physical id : 1
core id     : 0

processor   : 3
physical id : 1
core id     : 1
"""

        result = self.parser.parse(content)

        self.assertEqual(result.physical_cores, 4)

    def test_missing_optional_fields(self):
        """Vérifie le comportement lorsque certains champs sont absents."""

        content = """
processor : 0
cpu MHz   : 2200.000
"""

        result = self.parser.parse(content)

        self.assertEqual(result.model, "Inconnu")
        self.assertEqual(result.cache_size, "Inconnu")
        self.assertEqual(result.physical_cores, 0)
        self.assertEqual(result.frequencies_mhz, [2200.0])

    def test_empty_content(self):
        """Vérifie le rejet d'un contenu CPU vide."""

        with self.assertRaisesRegex(
            ValueError,
            "Aucune information CPU disponible"
        ):
            self.parser.parse("")

    def test_invalid_frequency(self):
        """Vérifie qu'une fréquence non numérique est ignorée."""

        content = """
processor   : 0
model name  : Intel Core i5
cpu MHz     : invalid
physical id : 0
core id     : 0
"""

        result = self.parser.parse(content)

        self.assertEqual(result.frequencies_mhz, [])
        self.assertEqual(result.physical_cores, 1)

    def test_missing_last_blank_line(self):
        """Vérifie que le dernier bloc est traité sans ligne vide finale."""

        content = (
            "processor   : 0\n"
            "model name  : Intel Core i5\n"
            "cpu MHz     : 2500.000\n"
            "physical id : 0\n"
            "core id     : 0"
        )

        result = self.parser.parse(content)

        self.assertEqual(result.model, "Intel Core i5")
        self.assertEqual(result.physical_cores, 1)
        self.assertEqual(result.frequencies_mhz, [2500.0])


if __name__ == "__main__":
    unittest.main()