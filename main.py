import time
import os

from monitoring.cli.arguments import create_parser
from monitoring.cli.display import (
    display_hardware,
    display_files,
    display_tree,
    display_processes
)

from monitoring.services.system_service import SystemService
from monitoring.services.hardware_service import HardwareService
from monitoring.services.filesystem_service import FileSystemService
from monitoring.services.process_service import ProcessService


def main():
    """Exécute la fonctionnalité demandée en ligne de commande."""

    parser = create_parser()
    args = parser.parse_args()

    if args.command == "system":

        service = SystemService()
        info = service.get_system_info()

        print("\n========== SYSTÈME ==========")

        print(f"Machine       : {info.hostname}")
        print(f"Noyau         : {info.kernel_name}")
        print(f"Version       : {info.kernel_release}")
        print(f"Architecture  : {info.architecture}")
        print(f"CPU logiques  : {info.cpu_count}")
        print(f"UID           : {info.uid}")
        print(f"GID           : {info.gid}")
        print(f"Groupes       : {info.groups}")
        print(f"Répertoire    : {info.current_directory}")
        print(f"PID           : {info.pid}")
        print(f"PPID          : {info.ppid}")
        print(f"Charge moyenne : {info.load_average}")

        print("\nVariables d'environnement :")

        for key, value in sorted(info.environment.items()):
            print(f"{key}={value}")

    elif args.command == "hardware":

        service = HardwareService()

        # Sans --watch, les informations sont affichées une seule fois.
        if args.watch is None:

            info = service.get_hardware_info()
            display_hardware(info)

        else:

            if args.watch <= 0:
                parser.error("--watch doit être supérieur à zéro")

            try:
                while True:

                    # Efface l'écran et replace le curseur au début.
                    os.system("clear")
                    # Les données sont relues à chaque itération.
                    info = service.get_hardware_info()
                    display_hardware(info)

                    print(
                        f"\nRafraîchissement : {args.watch:g} s"
                        "\nAppuyez sur Ctrl+C pour arrêter."
                    )

                    time.sleep(args.watch)

            except KeyboardInterrupt:
                # Ctrl+C interrompt proprement la boucle.
                print("\nSurveillance arrêtée.")

    elif args.command == "files":

        service = FileSystemService()

        try:
            if args.tree:

                tree = service.build_tree(args.path)
                display_tree(tree)

            elif args.recursive:

                entries = service.walk_directory(args.path)
                display_files(entries)

            else:

                entries = service.list_directory(args.path)
                display_files(entries)

        except (OSError, ValueError) as error:
            parser.error(str(error))

    elif args.command == "processes":

        service = ProcessService()

        processes = service.list_processes()

        # Le filtrage est effectué avant le tri et la limitation.
        if args.name:
            processes = service.filter_by_name(
                processes,
                args.name
            )

        if args.sort == "memory":
            processes = service.sort_by_memory(processes)

        if args.limit is not None:

            if args.limit <= 0:
                parser.error("--limit doit être supérieur à zéro")

            processes = processes[:args.limit]

        display_processes(
            processes,
            show_command=args.full
        )


if __name__ == "__main__":
    main()