import os

from monitoring.models.process import ProcessInfo
from monitoring.parsers.process_parser import ProcessParser


class ProcessService:
    """Service de collecte et de traitement des processus Linux."""

    PROC_PATH = "/proc"

    def __init__(self):
        self.parser = ProcessParser()

    def get_process(self, pid: int) -> ProcessInfo:
        """Récupère les informations associées à un PID."""

        process_path = os.path.join(self.PROC_PATH, str(pid))

        # Lecture du nom du processus.
        with open(
            os.path.join(process_path, "comm"),
            "r",
            encoding="utf-8"
        ) as file:
            comm = file.read()

        # Lecture de l'état, du PPID et de la mémoire.
        with open(
            os.path.join(process_path, "status"),
            "r",
            encoding="utf-8"
        ) as file:
            status = file.read()

        # Lecture binaire des arguments du processus.
        with open(
            os.path.join(process_path, "cmdline"),
            "rb"
        ) as file:
            cmdline = file.read()

        return self.parser.parse(pid, comm, status, cmdline)

    def list_processes(self) -> list[ProcessInfo]:
        """Retourne les processus accessibles dans /proc."""

        processes = []

        # Les répertoires numériques correspondent aux PID.
        for entry in os.scandir(self.PROC_PATH):

            if not entry.name.isdigit():
                continue

            pid = int(entry.name)

            try:
                process = self.get_process(pid)
                processes.append(process)

            except (FileNotFoundError, ProcessLookupError):
                # Un processus peut disparaître pendant la lecture.
                continue

            except PermissionError:
                # Certains processus ne sont pas accessibles
                # à l'utilisateur courant.
                continue

        return sorted(processes, key=lambda process: process.pid)

    def filter_by_name(
        self,
        processes: list[ProcessInfo],
        name: str
    ) -> list[ProcessInfo]:
        """Filtre les processus dont le nom contient une chaîne."""

        return [
            process
            for process in processes
            if name.lower() in process.name.lower()
        ]

    def sort_by_memory(
        self,
        processes: list[ProcessInfo]
    ) -> list[ProcessInfo]:
        """Trie les processus par consommation mémoire décroissante."""

        return sorted(
            processes,
            key=lambda process: process.memory_kb,
            reverse=True
        )