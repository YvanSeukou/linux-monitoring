import unittest

from monitoring.parsers.memory_parser import MemoryParser
from monitoring.models.hardware import MemoryInfo


class TestMemoryParser(unittest.TestCase):
    """Vérifie l'analyse et la cohérence des informations mémoire."""

    def setUp(self):
        """Initialise un parser avant chaque test."""
        self.parser = MemoryParser()

    def test_parse_valid_memory(self):
        """Vérifie l'extraction et le calcul des informations mémoire."""

        content = """
MemTotal:        8000000 kB
MemFree:         1000000 kB
MemAvailable:    2000000 kB
SwapTotal:       4000000 kB
SwapFree:        3000000 kB
"""

        result = self.parser.parse(content)

        # Vérification du type de l'objet retourné.
        self.assertIsInstance(result, MemoryInfo)

        # Vérification des valeurs extraites.
        self.assertEqual(result.total_kb, 8000000)
        self.assertEqual(result.available_kb, 2000000)
        self.assertEqual(result.swap_total_kb, 4000000)

        # 75 % de la mémoire est utilisée.
        self.assertAlmostEqual(result.used_percent, 75.0)

        # 1 000 000 kB de swap sont utilisés.
        self.assertEqual(result.swap_used_kb, 1000000)

    def test_missing_required_field(self):
        """Vérifie le rejet d'une information indispensable absente."""

        content = """
MemTotal:        8000000 kB
MemAvailable:    2000000 kB
SwapTotal:       4000000 kB
"""

        with self.assertRaisesRegex(
            ValueError,
            "Information mémoire manquante : SwapFree"
        ):
            self.parser.parse(content)

    def test_invalid_total_memory(self):
        """Vérifie le rejet d'une quantité totale de RAM nulle."""

        content = """
MemTotal:        0 kB
MemAvailable:    0 kB
SwapTotal:       4000000 kB
SwapFree:        3000000 kB
"""

        with self.assertRaisesRegex(
            ValueError,
            "Quantité totale de mémoire invalide"
        ):
            self.parser.parse(content)

    def test_available_memory_greater_than_total(self):
        """Vérifie la cohérence entre mémoire totale et disponible."""

        content = """
MemTotal:        8000000 kB
MemAvailable:    9000000 kB
SwapTotal:       4000000 kB
SwapFree:        3000000 kB
"""

        with self.assertRaisesRegex(
            ValueError,
            "Quantité de mémoire disponible invalide"
        ):
            self.parser.parse(content)

    def test_invalid_swap_values(self):
        """Vérifie le rejet de valeurs swap incohérentes."""

        content = """
MemTotal:        8000000 kB
MemAvailable:    2000000 kB
SwapTotal:       4000000 kB
SwapFree:        5000000 kB
"""

        with self.assertRaisesRegex(
            ValueError,
            "Informations swap incohérentes"
        ):
            self.parser.parse(content)

    def test_invalid_numeric_value(self):
        """Vérifie le comportement face à une valeur non numérique."""

        content = """
MemTotal:        invalid kB
MemAvailable:    2000000 kB
SwapTotal:       4000000 kB
SwapFree:        3000000 kB
"""

        with self.assertRaisesRegex(
            ValueError,
            "Information mémoire manquante : MemTotal"
        ):
            self.parser.parse(content)

    def test_memory_without_swap(self):
        """Vérifie le traitement d'un système sans espace swap."""

        content = """
MemTotal:        8000000 kB
MemAvailable:    4000000 kB
SwapTotal:       0 kB
SwapFree:        0 kB
"""

        result = self.parser.parse(content)

        self.assertAlmostEqual(result.used_percent, 50.0)
        self.assertEqual(result.swap_total_kb, 0)
        self.assertEqual(result.swap_used_kb, 0)


if __name__ == "__main__":
    unittest.main()