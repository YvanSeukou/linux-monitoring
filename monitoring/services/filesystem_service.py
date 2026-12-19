import os

from monitoring.models.filesystem import FileInfo


class FileSystemService:
    """Service de consultation des fichiers et répertoires."""

    def list_directory(self, path: str) -> list[FileInfo]:
        """Retourne les éléments directement présents dans un répertoire."""

        entries = []

        with os.scandir(path) as directory:
            for entry in directory:

                # Les liens symboliques ne sont pas suivis.
                is_directory = entry.is_dir(follow_symlinks=False)

                # La taille n'est récupérée que pour les fichiers ordinaires.
                size = (
                    entry.stat(follow_symlinks=False).st_size
                    if entry.is_file(follow_symlinks=False)
                    else 0
                )

                entries.append(
                    FileInfo(
                        name=entry.name,
                        path=entry.path,
                        is_directory=is_directory,
                        size=size
                    )
                )

        return sorted(entries, key=lambda item: item.name)


    def walk_directory(self, path: str) -> list[FileInfo]:
        """Parcourt récursivement les fichiers et sous-répertoires."""

        entries = []

        for root, directories, files in os.walk(path):

            for name in sorted(directories + files):

                full_path = os.path.join(root, name)

                # Les liens symboliques ne sont pas considérés
                # comme des répertoires à parcourir.
                is_directory = (
                    os.path.isdir(full_path)
                    and not os.path.islink(full_path)
                )

                size = (
                    os.stat(full_path, follow_symlinks=False).st_size
                    if os.path.isfile(full_path)
                    and not os.path.islink(full_path)
                    else 0
                )

                entries.append(
                    FileInfo(
                        name=name,
                        path=full_path,
                        is_directory=is_directory,
                        size=size
                    )
                )

        return entries


    def build_tree(self, path: str) -> FileInfo:
        """Construit une représentation récursive d'un répertoire."""

        if not os.path.isdir(path):
            raise NotADirectoryError(
                f"Le chemin n'est pas un répertoire : {path}"
            )

        root = FileInfo(
            name=os.path.basename(os.path.abspath(path)),
            path=os.path.abspath(path),
            is_directory=True
        )

        # Chaque sous-répertoire est représenté par un nœud.
        for entry in self.list_directory(path):

            if entry.is_directory:
                try:
                    entry = self.build_tree(entry.path)
                except PermissionError:
                    # Le répertoire reste visible même si son
                    # contenu n'est pas accessible.
                    pass

            root.children.append(entry)

        return root