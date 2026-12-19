from monitoring.models.process import ProcessInfo


class ProcessParser:
    """Interprète les informations provenant des fichiers /proc."""

    def parse(
        self,
        pid: int,
        comm: str,
        status: str,
        cmdline: bytes
    ) -> ProcessInfo:
        """
        Construit les informations d'un processus à partir
        des données fournies par le noyau Linux.
        """

        # Le fichier comm contient le nom du processus.
        name = comm.strip()

        # Les informations de status sont organisées
        # sous forme de couples clé/valeur.
        status_data = {}

        for line in status.splitlines():

            if ":" not in line:
                continue

            key, value = line.split(":", 1)
            status_data[key.strip()] = value.strip()

        # Certaines informations peuvent être absentes
        # selon le processus ou son état.
        state = status_data.get("State", "Inconnu")

        ppid = int(status_data.get("PPid", 0))

        # VmRSS est exprimé en kB.
        memory_value = status_data.get("VmRSS", "0 kB")
        memory_kb = int(memory_value.split()[0])

        # Les arguments de cmdline sont séparés par des octets NUL.
        arguments = cmdline.split(b"\0")

        command = " ".join(
            argument.decode("utf-8", errors="replace")
            for argument in arguments
            if argument
        )

        return ProcessInfo(
            pid=pid,
            name=name,
            state=state,
            ppid=ppid,
            memory_kb=memory_kb,
            command=command
        )