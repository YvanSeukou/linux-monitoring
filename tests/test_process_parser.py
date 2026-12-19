import unittest

from monitoring.models.process import ProcessInfo
from monitoring.parsers.process_parser import ProcessParser


class TestProcessParser(unittest.TestCase):
    """Vérifie l'interprétation des informations des processus."""

    def setUp(self):
        """Initialise un parser avant chaque test."""
        self.parser = ProcessParser()

    def test_parse_valid_process(self):
        """Vérifie l'extraction des informations d'un processus."""

        result = self.parser.parse(
            pid=1234,
            comm="python3\n",
            status=(
                "Name:\tpython3\n"
                "State:\tS (sleeping)\n"
                "PPid:\t1000\n"
                "VmRSS:\t20480 kB\n"
            ),
            cmdline=b"python3\0main.py\0--verbose\0"
        )

        self.assertIsInstance(result, ProcessInfo)
        self.assertEqual(result.pid, 1234)
        self.assertEqual(result.name, "python3")
        self.assertEqual(result.state, "S (sleeping)")
        self.assertEqual(result.ppid, 1000)
        self.assertEqual(result.memory_kb, 20480)
        self.assertEqual(
            result.command,
            "python3 main.py --verbose"
        )

    def test_missing_optional_fields(self):
        """Vérifie les valeurs utilisées lorsque des champs sont absents."""

        result = self.parser.parse(
            pid=200,
            comm="worker\n",
            status="Name:\tworker\n",
            cmdline=b""
        )

        self.assertEqual(result.name, "worker")
        self.assertEqual(result.state, "Inconnu")
        self.assertEqual(result.ppid, 0)
        self.assertEqual(result.memory_kb, 0)
        self.assertEqual(result.command, "")

    def test_empty_command_line(self):
        """Vérifie le traitement d'une commande vide."""

        result = self.parser.parse(
            pid=300,
            comm="kworker\n",
            status="State:\tI (idle)\nPPid:\t2\n",
            cmdline=b""
        )

        self.assertEqual(result.command, "")

    def test_command_line_without_final_null(self):
        """Vérifie une ligne de commande sans séparateur final."""

        result = self.parser.parse(
            pid=400,
            comm="python3\n",
            status="State:\tR (running)\n",
            cmdline=b"python3\0script.py"
        )

        self.assertEqual(result.command, "python3 script.py")

    def test_invalid_utf8_command(self):
        """Vérifie le décodage d'une commande contenant des octets invalides."""

        result = self.parser.parse(
            pid=500,
            comm="application\n",
            status="State:\tS (sleeping)\n",
            cmdline=b"application\0\xffargument\0"
        )

        # Le décodage remplace les octets UTF-8 invalides.
        self.assertIn("\ufffd", result.command)
        self.assertTrue(result.command.startswith("application"))

    def test_invalid_ppid(self):
        """Vérifie le comportement face à un PPID non numérique."""

        with self.assertRaises(ValueError):
            self.parser.parse(
                pid=600,
                comm="service\n",
                status="PPid:\tinvalid\n",
                cmdline=b"service\0"
            )

    def test_invalid_memory(self):
        """Vérifie le comportement face à une valeur mémoire invalide."""

        with self.assertRaises(ValueError):
            self.parser.parse(
                pid=700,
                comm="service\n",
                status="PPid:\t1\nVmRSS:\tinvalid kB\n",
                cmdline=b"service\0"
            )


if __name__ == "__main__":
    unittest.main()