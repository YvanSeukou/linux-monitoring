from dataclasses import dataclass, field


@dataclass
class SystemInfo:
    """Représente les informations générales d'un système Linux."""

    hostname: str
    kernel_name: str
    kernel_release: str
    kernel_version: str
    architecture: str
    cpu_count: int | None

    uid: int
    gid: int
    groups: list[int]

    current_directory: str
    pid: int
    ppid: int

    load_average: tuple[float, float, float]

    environment: dict[str, str] = field(default_factory=dict)