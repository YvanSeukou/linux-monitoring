from dataclasses import dataclass, field


@dataclass
class FileInfo:
    """Représente un fichier ou un répertoire du système."""

    name: str
    path: str
    is_directory: bool
    size: int = 0
    children: list["FileInfo"] = field(default_factory=list)