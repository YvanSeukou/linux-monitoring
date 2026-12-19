from pathlib import Path

from monitoring.models.hardware import HardwareInfo
from monitoring.parsers.cpu_parser import CPUParser
from monitoring.parsers.memory_parser import MemoryParser


class HardwareService:
    """Service de collecte des informations matérielles."""

    CPUINFO_PATH = Path("/proc/cpuinfo")
    MEMINFO_PATH = Path("/proc/meminfo")

    def __init__(self):
        self.cpu_parser = CPUParser()
        self.memory_parser = MemoryParser()

    def get_hardware_info(self) -> HardwareInfo:
        """Lit les fichiers système et retourne les informations matérielles."""

        # Les fichiers virtuels de /proc sont lus à chaque appel.
        with self.CPUINFO_PATH.open("r", encoding="utf-8") as file:
            cpu_content = file.read()

        with self.MEMINFO_PATH.open("r", encoding="utf-8") as file:
            memory_content = file.read()

        cpu = self.cpu_parser.parse(cpu_content)
        memory = self.memory_parser.parse(memory_content)

        return HardwareInfo(
            cpu=cpu,
            memory=memory
        )