import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from monitoring.cli.arguments import create_parser
from monitoring.cli.display import (
    display_files,
    display_hardware,
    display_processes,
    display_tree,
    progress_bar,
)
from monitoring.models.filesystem import FileInfo
from monitoring.models.hardware import CPUInfo, HardwareInfo, MemoryInfo
from monitoring.models.process import ProcessInfo
from monitoring.services.filesystem_service import FileSystemService
from monitoring.services.hardware_service import HardwareService
from monitoring.services.system_service import SystemService


class TestFileSystemService(unittest.TestCase):
    """Vérifie l'exploration des fichiers et des répertoires."""

    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)

        self.root = Path(self.temporary_directory.name)
        (self.root / "document.txt").write_text("Bonjour Linux", encoding="utf-8")
        (self.root / "documents").mkdir()
        (self.root / "documents" / "notes.txt").write_text(
            "Tests Python", encoding="utf-8"
        )

        self.service = FileSystemService()

    def test_list_directory(self):
        entries = self.service.list_directory(str(self.root))

        self.assertEqual(
            [entry.name for entry in entries],
            ["document.txt", "documents"]
        )

        file = next(entry for entry in entries if entry.name == "document.txt")
        self.assertFalse(file.is_directory)
        self.assertEqual(file.size, len("Bonjour Linux".encode("utf-8")))

    def test_walk_directory(self):
        entries = self.service.walk_directory(str(self.root))

        self.assertEqual(
            {entry.name for entry in entries},
            {"document.txt", "documents", "notes.txt"}
        )

    def test_build_tree(self):
        tree = self.service.build_tree(str(self.root))

        self.assertTrue(tree.is_directory)

        directory = next(
            child for child in tree.children
            if child.name == "documents"
        )

        self.assertEqual(len(directory.children), 1)
        self.assertEqual(directory.children[0].name, "notes.txt")

    def test_invalid_tree_path(self):
        with self.assertRaises(NotADirectoryError):
            self.service.build_tree(str(self.root / "absent"))


class TestHardwareService(unittest.TestCase):
    """Vérifie la lecture et l'analyse des informations matérielles."""

    def test_get_hardware_info(self):
        cpu_content = (
            "processor : 0\n"
            "model name : Test CPU\n"
            "cpu MHz : 2500.000\n"
            "cache size : 4096 KB\n"
            "physical id : 0\n"
            "core id : 0\n"
        )

        memory_content = (
            "MemTotal: 8000000 kB\n"
            "MemAvailable: 4000000 kB\n"
            "SwapTotal: 2000000 kB\n"
            "SwapFree: 1500000 kB\n"
        )

        with tempfile.TemporaryDirectory() as directory:
            cpu_path = Path(directory) / "cpuinfo"
            memory_path = Path(directory) / "meminfo"

            cpu_path.write_text(cpu_content, encoding="utf-8")
            memory_path.write_text(memory_content, encoding="utf-8")

            with patch.object(HardwareService, "CPUINFO_PATH", cpu_path):
                with patch.object(HardwareService, "MEMINFO_PATH", memory_path):
                    result = HardwareService().get_hardware_info()

        self.assertIsInstance(result, HardwareInfo)
        self.assertEqual(result.cpu.model, "Test CPU")
        self.assertEqual(result.cpu.physical_cores, 1)
        self.assertEqual(result.memory.used_percent, 50.0)
        self.assertEqual(result.memory.swap_used_kb, 500000)


class TestSystemService(unittest.TestCase):
    """Vérifie les informations collectées sur le système courant."""

    def test_get_system_info(self):
        result = SystemService().get_system_info()

        self.assertEqual(result.hostname, os.uname().nodename)
        self.assertEqual(result.uid, os.getuid())
        self.assertEqual(result.gid, os.getgid())
        self.assertEqual(result.pid, os.getpid())
        self.assertEqual(result.current_directory, os.getcwd())
        self.assertEqual(len(result.load_average), 3)
        self.assertIsInstance(result.environment, dict)


class TestArguments(unittest.TestCase):
    """Vérifie l'interprétation des arguments de la CLI."""

    def setUp(self):
        self.parser = create_parser()

    def test_system_command(self):
        args = self.parser.parse_args(["system"])
        self.assertEqual(args.command, "system")

    def test_hardware_watch(self):
        args = self.parser.parse_args(["hardware", "--watch", "2"])
        self.assertEqual(args.watch, 2.0)

    def test_files_recursive(self):
        args = self.parser.parse_args(
            ["files", "--path", "/tmp", "--recursive"]
        )
        self.assertEqual(args.path, "/tmp")
        self.assertTrue(args.recursive)

    def test_files_exclusive_options(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                self.parser.parse_args(
                    ["files", "--recursive", "--tree"]
                )
        self.assertEqual(error.exception.code, 2)

    def test_process_options(self):
        args = self.parser.parse_args([
            "processes", "--name", "python",
            "--sort", "memory", "--limit", "5", "--full"
        ])

        self.assertEqual(args.name, "python")
        self.assertEqual(args.sort, "memory")
        self.assertEqual(args.limit, 5)
        self.assertTrue(args.full)


class TestDisplay(unittest.TestCase):
    """Vérifie la présentation des informations dans le terminal."""

    def capture(self, function, *args, **kwargs):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            function(*args, **kwargs)
        return output.getvalue()

    def test_progress_bar(self):
        result = progress_bar(50, width=10)

        self.assertIn("50.0%", result)
        self.assertIn("█████░░░░░", result)

    def test_display_files(self):
        entries = [
            FileInfo(
                name="test.txt",
                path="/tmp/test.txt",
                is_directory=False,
                size=128
            )
        ]

        output = self.capture(display_files, entries)

        self.assertIn("test.txt", output)
        self.assertIn("128", output)

    def test_display_tree(self):
        root = FileInfo(
            name="racine",
            path="/tmp/racine",
            is_directory=True,
            children=[
                FileInfo(
                    name="test.txt",
                    path="/tmp/racine/test.txt",
                    is_directory=False,
                    size=64
                )
            ]
        )

        output = self.capture(display_tree, root)

        self.assertIn("racine/", output)
        self.assertIn("    test.txt (64 octets)", output)

    def test_display_processes(self):
        processes = [
            ProcessInfo(
                pid=123,
                name="python3",
                state="S",
                ppid=1,
                memory_kb=1024,
                command="python3 main.py"
            )
        ]

        output = self.capture(
            display_processes,
            processes,
            show_command=True
        )

        self.assertIn("python3", output)
        self.assertIn("python3 main.py", output)
        self.assertIn("1024", output)

    def test_display_hardware(self):
        info = HardwareInfo(
            cpu=CPUInfo(
                model="Test CPU",
                physical_cores=2,
                frequencies_mhz=[2500.0],
                cache_size="4096 KB"
            ),
            memory=MemoryInfo(
                total_kb=8000000,
                available_kb=4000000,
                used_percent=50.0,
                swap_total_kb=2000000,
                swap_used_kb=500000
            )
        )

        output = self.capture(display_hardware, info)

        self.assertIn("Test CPU", output)
        self.assertIn("50.0%", output)
        self.assertIn("2500.00 MHz", output)


class TestCLI(unittest.TestCase):
    """Vérifie l'exécution des commandes depuis le terminal."""

    def run_command(self, *arguments):
        return subprocess.run(
            [sys.executable, "main.py", *arguments],
            capture_output=True,
            text=True,
            timeout=15
        )

    def test_system_command(self):
        result = self.run_command("system")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("SYSTÈME", result.stdout)

    def test_hardware_command(self):
        result = self.run_command("hardware")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PROCESSEUR", result.stdout)
        self.assertIn("MÉMOIRE", result.stdout)

    def test_files_command(self):
        result = self.run_command("files", "--path", "tests")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("TYPE", result.stdout)

    def test_processes_command(self):
        result = self.run_command("processes", "--limit", "3")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PID", result.stdout)

    def test_invalid_limit(self):
        result = self.run_command("processes", "--limit", "0")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--limit doit être supérieur à zéro", result.stderr)

    def test_invalid_watch(self):
        result = self.run_command("hardware", "--watch", "0")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--watch doit être supérieur à zéro", result.stderr)


if __name__ == "__main__":
    unittest.main()
