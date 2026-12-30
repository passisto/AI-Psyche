"""Chemins et adaptations du bureau. Les données restent dans le profil utilisateur."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def data_dir(platform=sys.platform, env=os.environ, home=None):
    home = home or Path.home()
    if platform == "win32":
        return Path(env.get("LOCALAPPDATA", home / "AppData/Local")) / "AI Psyche"
    if platform.startswith("linux"):
        root = Path(env.get("XDG_DATA_HOME", home / ".local/share"))
        return (root if root.is_absolute() else home / ".local/share") / "ai-psyche"
    return home / "Library/Application Support/AI Psyche"


def executable(name, platform=sys.platform):
    return name + (".exe" if platform == "win32" else "")


def lock_file(stream):
    if sys.platform == "win32":
        import msvcrt

        stream.seek(0)
        msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)


def infer_process(command, text, platform=sys.platform):
    if platform != "win32":
        # Sur le processeur d'une VM Linux, la synthèse du 30B relit toute la
        # lettre et peut dépasser dix minutes, même quand les jetons arrivent.
        timeout = 1800 if platform.startswith("linux") else 600
        return subprocess.run(
            command, input=text.encode(), capture_output=True, timeout=timeout, check=True
        )
    # llama.cpp Windows ne dispose pas de /dev/stdin. Garder aussi le schéma
    # hors de la ligne de commande Windows, limitée à 32 767 caractères.
    with tempfile.TemporaryDirectory(prefix="psyche-") as tmp:
        args = command.copy()
        prompt = Path(tmp) / "demande.txt"
        flag = "--grammar" if "--grammar" in args else "--json-schema"
        schema = Path(tmp) / ("sortie.gbnf" if flag == "--grammar" else "schema.json")
        prompt.write_bytes(text.encode("utf-8"))
        index = args.index(flag)
        schema.write_bytes(args[index + 1].encode("utf-8"))
        args[index : index + 2] = [flag + "-file", str(schema)]
        args[args.index("-f") + 1] = str(prompt)
        return subprocess.run(
            args, creationflags=0x08000000, capture_output=True, timeout=600, check=True
        )
