from monitoring.models.hardware import CPUInfo


class CPUParser:
    """Analyse les informations du processeur fournies par Linux."""

    def parse(self, content: str) -> CPUInfo:
        """
        Transforme le contenu de /proc/cpuinfo en données structurées.

        Args:
            content: Contenu du fichier système.

        Returns:
            CPUInfo: Informations extraites du processeur.
        """

        processors = []
        current_processor = {}

        # Chaque bloc du fichier correspond à un processeur logique.
        for line in content.splitlines():

            line = line.strip()

            if not line:
                if current_processor:
                    processors.append(current_processor)
                    current_processor = {}
                continue

            if ":" in line:
                key, value = line.split(":", 1)
                current_processor[key.strip()] = value.strip()

        if current_processor:
            processors.append(current_processor)

        if not processors:
            raise ValueError("Aucune information CPU disponible")

        first = processors[0]

        model = first.get("model name", "Inconnu")
        cache_size = first.get("cache size", "Inconnu")

        frequencies = []
        physical_cores = set()

        for processor in processors:

            frequency = processor.get("cpu MHz")

            if frequency:
                try:
                    frequencies.append(float(frequency))
                except ValueError:
                    pass

            physical_id = processor.get("physical id")
            core_id = processor.get("core id")

            if physical_id is not None and core_id is not None:
                physical_cores.add((physical_id, core_id))

        # Certains systèmes ne fournissent pas les identifiants physiques.
        # Dans ce cas, le nombre exact de cœurs reste indéterminé.
        core_count = len(physical_cores)

        return CPUInfo(
            model=model,
            physical_cores=core_count,
            frequencies_mhz=frequencies,
            cache_size=cache_size
        )