import unittest
import os
import tempfile
from unittest.mock import patch, Mock

from monitoring.models.process import ProcessInfo
from monitoring.services.process_service import ProcessService


class TestProcessService(unittest.TestCase):
    """Vérifie la collecte et le traitement des processus Linux."""

    def setUp(self):
        """Prépare le service et des processus de référence."""

        self.service = ProcessService()

        self.processes = [
            ProcessInfo(
                pid=300,
                name="python3",
                state="S (sleeping)",
                ppid=1,
                memory_kb=50000,
                command="python3 main.py"
            ),
            ProcessInfo(
                pid=100,
                name="Firefox",
                state="R (running)",
                ppid=1,
                memory_kb=150000,
                command="firefox"
            ),
            ProcessInfo(
                pid=200,
                name="nginx",
                state="S (sleeping)",
                ppid=1,
                memory_kb=20000,
                command="nginx"
            )
        ]

    def test_filter_by_name(self):
        """Vérifie le filtrage sans distinction de casse."""

        result = self.service.filter_by_name(
            self.processes,
            "FIRE"
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].name, "Firefox")

    def test_sort_by_memory(self):
        """Vérifie le tri décroissant par consommation mémoire."""

        result = self.service.sort_by_memory(self.processes)

        self.assertEqual(
            [process.pid for process in result],
            [100, 300, 200]
        )

    def test_list_processes_sorted_by_pid(self):
        """Vérifie que les processus sont classés par PID croissant."""

        entries = [
            Mock(name="300"),
            Mock(name="100"),
            Mock(name="200")
        ]

        # Chaque entrée représente un répertoire numérique de /proc.
        for entry, pid in zip(entries, [300, 100, 200]):
            entry.name = str(pid)

        process_by_pid = {
            process.pid: process
            for process in self.processes
        }

        with patch(
            "monitoring.services.process_service.os.scandir",
            return_value=entries
        ):
            with patch.object(
                self.service,
                "get_process",
                side_effect=lambda pid: process_by_pid[pid]
            ):
                result = self.service.list_processes()

        self.assertEqual(
            [process.pid for process in result],
            [100, 200, 300]
        )

    def test_process_disappears(self):
        """Vérifie qu'un processus disparu est ignoré."""

        entry = Mock()
        entry.name = "1234"

        with patch(
            "monitoring.services.process_service.os.scandir",
            return_value=[entry]
        ):
            with patch.object(
                self.service,
                "get_process",
                side_effect=FileNotFoundError
            ):
                result = self.service.list_processes()

        self.assertEqual(result, [])

    def test_permission_denied(self):
        """Vérifie qu'un processus inaccessible est ignoré."""

        entry = Mock()
        entry.name = "1234"

        with patch(
            "monitoring.services.process_service.os.scandir",
            return_value=[entry]
        ):
            with patch.object(
                self.service,
                "get_process",
                side_effect=PermissionError
            ):
                result = self.service.list_processes()

        self.assertEqual(result, [])

    def test_non_numeric_entries(self):
        """Vérifie que les répertoires non numériques sont ignorés."""

        entries = []

        for name in ["self", "thread-self", "net"]:
            entry = Mock()
            entry.name = name
            entries.append(entry)

        with patch(
            "monitoring.services.process_service.os.scandir",
            return_value=entries
        ):
            with patch.object(
                self.service,
                "get_process"
            ) as mocked_get_process:
                result = self.service.list_processes()

        self.assertEqual(result, [])
        mocked_get_process.assert_not_called()

    def test_get_process(self):
        """Vérifie la lecture des fichiers associés à un processus."""

        # Un répertoire temporaire permet de simuler /proc.
        with tempfile.TemporaryDirectory() as directory:

            pid = 1234
            process_directory = os.path.join(directory, str(pid))

            os.mkdir(process_directory)

            # Création du fichier contenant le nom du processus.
            with open(
                os.path.join(process_directory, "comm"),
                "w",
                encoding="utf-8"
            ) as file:
                file.write("python3\n")

            # Création du fichier contenant les informations du processus.
            with open(
                os.path.join(process_directory, "status"),
                "w",
                encoding="utf-8"
            ) as file:
                file.write(
                    "Name:\tpython3\n"
                    "State:\tS (sleeping)\n"
                    "PPid:\t1000\n"
                    "VmRSS:\t20480 kB\n"
                )

            # Les arguments sont enregistrés sous forme binaire.
            with open(
                os.path.join(process_directory, "cmdline"),
                "wb"
            ) as file:
                file.write(b"python3\0main.py\0")

            # Le service utilise notre répertoire temporaire.
            with patch.object(
                ProcessService,
                "PROC_PATH",
                directory
            ):
                result = self.service.get_process(pid)

            self.assertEqual(result.pid, 1234)
            self.assertEqual(result.name, "python3")
            self.assertEqual(result.state, "S (sleeping)")
            self.assertEqual(result.ppid, 1000)
            self.assertEqual(result.memory_kb, 20480)
            self.assertEqual(result.command, "python3 main.py")

if __name__ == "__main__":
    unittest.main()