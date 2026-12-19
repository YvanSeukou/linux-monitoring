from monitoring.models.hardware import HardwareInfo
from monitoring.models.filesystem import FileInfo
from monitoring.models.process import ProcessInfo


def format_memory(kb: int) -> str:
    """Convertit une quantité de mémoire de kB en MiB."""

    return f"{kb / 1024:.2f} MiB"


def display_hardware(info: HardwareInfo) -> None:
    """Présente les informations matérielles dans le terminal."""

    cpu = info.cpu
    memory = info.memory

    print("\n========== PROCESSEUR ==========")

    print(f"Modèle              : {cpu.model}")

    cores = (
        str(cpu.physical_cores)
        if cpu.physical_cores > 0
        else "Non déterminé"
    )

    print(f"Cœurs physiques     : {cores}")
    print(f"Cache CPU           : {cpu.cache_size}")

    if cpu.frequencies_mhz:
        print("\nFréquences CPU :")

        for index, frequency in enumerate(cpu.frequencies_mhz):
            print(f"  CPU {index} : {frequency:.2f} MHz")

    else:
        print("Fréquences CPU      : Non disponibles")

    print("\n========== MÉMOIRE ==========")

    print(f"RAM totale          : {format_memory(memory.total_kb)}")
    print(f"RAM disponible      : {format_memory(memory.available_kb)}")
    print(f"RAM utilisée        : {progress_bar(memory.used_percent)}")
    print(f"Swap total          : {format_memory(memory.swap_total_kb)}")
    print(f"Swap utilisé        : {format_memory(memory.swap_used_kb)}")

def display_files(entries: list[FileInfo]) -> None:
    """Affiche les fichiers et répertoires avec leurs tailles."""

    print(f"{'TYPE':<12} {'TAILLE (octets)':>16}  NOM")
    print("-" * 60)

    for entry in entries:

        file_type = "Répertoire" if entry.is_directory else "Fichier"

        print(
            f"{file_type:<12} "
            f"{entry.size:>16}  "
            f"{entry.name}"
        )


def display_tree(node: FileInfo, level: int = 0) -> None:
    """Affiche récursivement une arborescence indentée."""

    # Chaque niveau ajoute quatre espaces d'indentation.
    indentation = "    " * level

    if node.is_directory:
        print(f"{indentation}{node.name}/")
    else:
        print(f"{indentation}{node.name} ({node.size} octets)")

    for child in node.children:
        display_tree(child, level + 1)

def display_processes(
    processes: list[ProcessInfo],
    show_command: bool = False
) -> None:
    """Affiche les processus dans un tableau aligné."""

    if show_command:
        print(
            f"{'PID':>8} "
            f"{'PPID':>8} "
            f"{'ÉTAT':<20} "
            f"{'RAM (kB)':>12} "
            f"{'NOM':<25} "
            f"COMMANDE"
        )
    else:
        print(
            f"{'PID':>8} "
            f"{'PPID':>8} "
            f"{'ÉTAT':<20} "
            f"{'RAM (kB)':>12} "
            f"NOM"
        )

    print("-" * 80)

    for process in processes:

        line = (
            f"{process.pid:>8} "
            f"{process.ppid:>8} "
            f"{process.state:<20} "
            f"{process.memory_kb:>12} "
            f"{process.name:<25}"
        )

        if show_command:
            line += f" {process.command}"

        print(line)

def colorize(text: str, color: str) -> str:
    """Applique une couleur ANSI à une chaîne de caractères."""

    colors = {
        "green": "\033[32m",
        "yellow": "\033[33m",
        "red": "\033[31m",
    }

    reset = "\033[0m"

    return f"{colors.get(color, '')}{text}{reset}"


def progress_bar(percent: float, width: int = 30) -> str:
    """Construit une barre représentant un pourcentage."""

    # Le pourcentage est limité à l'intervalle [0, 100].
    percent = max(0.0, min(100.0, percent))

    filled = int(width * percent / 100)
    empty = width - filled

    bar = "█" * filled + "░" * empty

    if percent >= 90:
        color = "red"
    elif percent >= 70:
        color = "yellow"
    else:
        color = "green"

    return f"{colorize(bar, color)} {percent:.1f}%"