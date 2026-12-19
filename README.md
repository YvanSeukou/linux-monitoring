# linux-monitoring

[![CI](https://github.com/YvanSeukou/linux-monitoring/actions/workflows/ci.yml/badge.svg)](https://github.com/YvanSeukou/linux-monitoring/actions/workflows/ci.yml)

Outil en ligne de commande, écrit en Python, pour **superviser un système Linux** depuis le terminal : informations système, utilisation du matériel en temps réel, exploration des fichiers et analyse des processus.

Projet de groupe réalisé dans le cadre du **Mastère Ingénierie DevOps (ESGI)**.

---

## Fonctionnalités

L'outil propose **4 commandes** :

| Commande | Rôle |
|---|---|
| `system` | Inventaire du système : nom de la machine, noyau et version, architecture, nombre de CPU logiques, UID/GID, groupes, répertoire courant, PID/PPID, charge moyenne et variables d'environnement |
| `hardware` | Utilisation du **CPU et de la mémoire**, en affichage unique ou en **surveillance continue** avec rafraîchissement configurable |
| `files` | Exploration du système de fichiers : listage d'un dossier, parcours récursif ou affichage en **arborescence** |
| `processes` | Liste des processus, avec **filtrage par nom**, **tri par consommation mémoire** et **limitation** du nombre de résultats |

---

## Prérequis

- Linux
- Python 3 (bibliothèque standard uniquement, aucune dépendance externe)

---

## Installation

```bash
git clone https://github.com/YvanSeukou/linux-monitoring.git
cd linux-monitoring
```

---

## Utilisation

### Informations système

```bash
python3 main.py system
```

### Matériel (CPU, RAM, disque)

```bash
# Affichage unique
python3 main.py hardware

# Surveillance en temps réel, rafraîchie toutes les 2 secondes (Ctrl+C pour arrêter)
python3 main.py hardware --watch 2
```

### Système de fichiers

```bash
# Contenu d'un dossier
python3 main.py files --path /var/log

# Parcours récursif
python3 main.py files --path /var/log --recursive

# Affichage en arborescence
python3 main.py files --path /var/log --tree
```

### Processus

```bash
# Tous les processus
python3 main.py processes

# Filtrer par nom
python3 main.py processes --name python

# Les 10 processus qui consomment le plus de mémoire
python3 main.py processes --sort memory --limit 10

# Afficher la ligne de commande complète
python3 main.py processes --full
```

Pour voir toutes les options :

```bash
python3 main.py --help
python3 main.py processes --help
```

---

## Tests

```bash
python3 -m unittest discover tests
```

Les tests et les commandes sont exécutés automatiquement à chaque push par un pipeline **GitHub Actions**, sur Python 3.10, 3.11 et 3.12.

---

## Architecture

Le projet est organisé en **quatre couches**, chacune avec une responsabilité unique :

```
linux-monitoring/
├── main.py                      # Point d'entrée : lit la commande et appelle le bon service
└── monitoring/
    ├── cli/                     # Interface en ligne de commande
    │   ├── arguments.py         #   définition des commandes et options (argparse)
    │   └── display.py           #   mise en forme de l'affichage dans le terminal
    ├── parsers/                 # Analyse des fichiers /proc (cpuinfo, meminfo, processus)
    ├── services/                # Logique métier : collecte des données sur le système
    │   ├── system_service.py
    │   ├── hardware_service.py
    │   ├── filesystem_service.py
    │   └── process_service.py
    └── models/                  # Structures de données manipulées par les services
tests/                           # 50 tests unitaires (unittest)
```

- **cli** : reçoit et valide les arguments de l'utilisateur, puis affiche les résultats.
- **parsers** : transforment le contenu brut de `/proc` en données structurées.
- **services** : interrogent le système Linux et renvoient des données structurées.
- **models** : définissent les objets échangés entre les services et l'affichage.

Cette séparation permet de faire évoluer l'affichage sans toucher à la collecte des données, et inversement.

### Gestion des erreurs

- Les valeurs invalides sont refusées avec un message clair (par exemple `--watch` ou `--limit` inférieurs ou égaux à zéro).
- Un chemin inexistant ou inaccessible pour `files` renvoie une erreur lisible au lieu d'un plantage.
- En mode `--watch`, `Ctrl+C` arrête proprement la surveillance.

---


## Auteur

**Yvan Seukou** : [GitHub](https://github.com/YvanSeukou) · [Portfolio](https://yvanseukou.netlify.app) · [LinkedIn](https://linkedin.com/in/yvanseukou)
