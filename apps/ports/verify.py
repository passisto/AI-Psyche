"""Contrôle des archives extraites. L’exécution native reste un test séparé."""

import os
import struct
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

from package import ROOT, digest


def x64(file, windows):
    with file.open("rb") as stream:
        if windows:
            assert stream.read(2) == b"MZ", file
            stream.seek(60)
            stream.seek(struct.unpack("<I", stream.read(4))[0])
            assert stream.read(6) == b"PE\0\0\x64\x86", file
        else:
            assert stream.read(6) == b"\x7fELF\x02\x01", file
            stream.seek(18)
            assert stream.read(2) == b"\x3e\x00", file
            assert os.access(file, os.X_OK), file


def verify(archive):
    win = archive.suffix == ".zip"
    with tempfile.TemporaryDirectory() as tmp:
        if win:
            with zipfile.ZipFile(archive) as z:
                assert z.testzip() is None
                z.extractall(tmp)
        else:
            with tarfile.open(archive) as t:
                for member in t.getmembers():
                    if member.isdir():
                        assert member.mode == 0o755, member.name
                    elif member.isfile():
                        assert member.mode in (0o644, 0o755), member.name
                t.extractall(tmp, filter="data")
        (base,) = Path(tmp).iterdir()
        res = base / "resources"
        exe = ".exe" if win else ""
        engine = res / "engine"
        x64(base / ("AI Psyche.exe" if win else "ai-psyche"), win)
        x64(res / "python" / ("python.exe" if win else "bin/python3"), win)
        x64(engine / "target/release" / ("psyche-importer" + exe), win)
        x64(res / "llama" / ("llama-completion" + exe), win)
        if win:
            assert (engine / "target/release/libcrypto-3-x64.dll").is_file()
            assert (res / "llama/llama-completion-impl.dll").is_file()
        else:
            for file in (
                "libllama.so.1",
                "libggml.so.1",
                "libllama-completion-impl.so",
            ):
                assert (res / "llama" / file).is_file()
            x64(base / "chrome_crashpad_handler", False)
        for file in (
            "main.dart.js",
            "assets/FontManifest.json",
            "canvaskit/canvaskit.wasm",
        ):
            assert (res / "app/web" / file).is_file()
        for file in base.rglob("*"):
            assert not file.is_symlink() or file.resolve(strict=True).is_relative_to(
                base.resolve()
            )
        modules = (
            res / "python" / ("Lib" if win else "lib/python3.12") / "site-packages"
        )
        for lib in ("reportlab", "pypdf", "PIL", "charset_normalizer"):
            assert (modules / lib / "__init__.py").is_file()
        # Exercer le code Python et les polices extraits dans un environnement Mac.
        # L’inférence est simulée et ne charge aucun texte réel.
        exercise = """
import sys,json
from pathlib import Path
from unittest.mock import patch
from reports import desktop, lettres
assert Path(lettres.__file__).resolve().is_relative_to(Path.cwd())
sys.path.insert(0,sys.argv[1])
from consultation_samples import archive
from test_lettres import Synthetic
root=Path.home()
source=root/'échantillon.json'
source.write_text(json.dumps(archive('atelier')))
out=desktop.HOME/'consultations'/'atelier'
with patch('reports.voice.Expert',return_value=Synthetic(lettres.CHOICES[0])):
    lettres.run(source,out)
result=desktop.consult('atelier')
assert result['format']=='courrier1'
assert 'signature' in result['synthese'] and 'paragraphe8' in result['detail']
"""
        subprocess.run(
            [
                sys.executable,
                "-E",
                "-s",
                "-B",
                "-X",
                "utf8",
                "-c",
                exercise,
                str(ROOT / "tests"),
            ],
            env=dict(os.environ, HOME=tmp),
            cwd=engine,
            check=True,
            stdout=subprocess.DEVNULL,
        )
    print(digest(archive), archive.name, flush=True)


if __name__ == "__main__":
    for filename in sys.argv[1:]:
        verify(Path(filename))
