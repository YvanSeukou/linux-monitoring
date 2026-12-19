from dataclasses import dataclass


@dataclass
class ProcessInfo:
    """Représente les informations d'un processus Linux."""

    pid: int
    name: str
    state: str
    ppid: int
    memory_kb: int
    command: str