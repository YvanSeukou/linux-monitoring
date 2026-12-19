from monitoring.models.hardware import MemoryInfo


class MemoryParser:
    """Analyse les informations mémoire fournies par Linux."""

    def parse(self, content: str) -> MemoryInfo:
        """
        Extrait les informations mémoire et calcule leur utilisation.

        Args:
            content: Contenu du fichier /proc/meminfo.

        Returns:
            MemoryInfo: Informations mémoire structurées.
        """

        memory = {}

        for line in content.splitlines():

            if ":" not in line:
                continue

            key, value = line.split(":", 1)

            # Les valeurs de /proc/meminfo sont généralement exprimées en kB.
            parts = value.strip().split()

            if not parts:
                continue

            try:
                memory[key.strip()] = int(parts[0])
            except ValueError:
                continue

        required = ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree")

        # Une donnée indispensable manquante empêche un calcul fiable.
        for key in required:
            if key not in memory:
                raise ValueError(f"Information mémoire manquante : {key}")

        total = memory["MemTotal"]
        available = memory["MemAvailable"]

        swap_total = memory["SwapTotal"]
        swap_free = memory["SwapFree"]

        if total <= 0:
            raise ValueError("Quantité totale de mémoire invalide")

        if not 0 <= available <= total:
            raise ValueError("Quantité de mémoire disponible invalide")

        if not 0 <= swap_free <= swap_total:
            raise ValueError("Informations swap incohérentes")

        # La mémoire utilisée est estimée à partir de la mémoire disponible.
        used_percent = ((total - available) / total) * 100

        swap_used = swap_total - swap_free

        return MemoryInfo(
            total_kb=total,
            available_kb=available,
            used_percent=used_percent,
            swap_total_kb=swap_total,
            swap_used_kb=swap_used
        )