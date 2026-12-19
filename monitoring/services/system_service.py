import os

from monitoring.models.system import SystemInfo


class SystemService:
    """Service chargé de récupérer les informations du système."""

    def get_system_info(self) -> SystemInfo:
        """
        Récupère les informations fournies par le système Linux.

        Returns:
            SystemInfo: Structure contenant les informations collectées.
        """

        # os.uname() retourne les caractéristiques du système d'exploitation.
        uname = os.uname()

        # Les variables d'environnement sont copiées dans un dictionnaire
        # pour disposer d'une représentation indépendante de os.environ.
        environment = dict(os.environ)

        # Construction du modèle à partir des informations récupérées.
        return SystemInfo(
            hostname=uname.nodename,
            kernel_name=uname.sysname,
            kernel_release=uname.release,
            kernel_version=uname.version,
            architecture=uname.machine,
            cpu_count=os.cpu_count(),

            uid=os.getuid(),
            gid=os.getgid(),
            groups=os.getgroups(),

            current_directory=os.getcwd(),
            pid=os.getpid(),
            ppid=os.getppid(),

            load_average=os.getloadavg(),

            environment=environment
        )