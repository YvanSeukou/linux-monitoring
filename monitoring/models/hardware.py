from dataclasses import dataclass


@dataclass
class CPUInfo:
    """Informations relatives au processeur."""

    model: str
    physical_cores: int
    frequencies_mhz: list[float]
    cache_size: str


@dataclass
class MemoryInfo:
    """Informations relatives à la mémoire système, exprimées en kB."""

    total_kb: int
    available_kb: int
    used_percent: float
    swap_total_kb: int
    swap_used_kb: int


@dataclass
class HardwareInfo:
    """Regroupe les informations matérielles du système."""

    cpu: CPUInfo
    memory: MemoryInfo