import argparse


def create_parser() -> argparse.ArgumentParser:
    """Configure les arguments de l'interface en ligne de commande."""

    parser = argparse.ArgumentParser(
        prog="monitoring",
        description="Outil de supervision d'un système Linux"
    )

    # Chaque sous-commande correspond à une fonctionnalité indépendante.
    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    subparsers.add_parser(
        "system",
        help="Afficher les informations générales du système"
    )

    hardware_parser = subparsers.add_parser(
        "hardware",
        help="Afficher les informations CPU et mémoire"
    )

    hardware_parser.add_argument(
        "--watch",
        type=float,
        metavar="SECONDS",
        help="Intervalle de rafraîchissement en secondes"
    )

    files_parser = subparsers.add_parser(
        "files",
        help="Explorer les fichiers et répertoires"
    )

    files_parser.add_argument(
        "--path",
        default=".",
        help="Répertoire à explorer"
    )

    # Les deux modes d'exploration ne peuvent pas être combinés.
    exploration = files_parser.add_mutually_exclusive_group()

    exploration.add_argument(
        "--recursive",
        action="store_true",
        help="Explorer les sous-répertoires"
    )

    exploration.add_argument(
        "--tree",
        action="store_true",
        help="Afficher une arborescence indentée"
    )

    processes_parser = subparsers.add_parser(
        "processes",
        help="Afficher les processus Linux"
    )

    processes_parser.add_argument(
        "--name",
        help="Filtrer les processus par nom"
    )

    processes_parser.add_argument(
        "--sort",
        choices=["pid", "memory"],
        default="pid",
        help="Critère de tri des processus"
    )

    processes_parser.add_argument(
        "--limit",
        type=int,
        help="Nombre maximal de processus à afficher"
    )

    processes_parser.add_argument(
        "--full",
        action="store_true",
        help="Afficher les lignes de commande complètes"
    )

    return parser