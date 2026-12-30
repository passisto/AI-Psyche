"""Assemble les deux livraisons à partir du cache vérifié, sans accès réseau."""

import hashlib
import json
import os
import shutil
import stat
import sys
import tarfile
import tempfile
import tomllib
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = Path(os.environ["PORTS"])
WEB = ROOT / "apps/flutter_app/build/web"
FONTS = CACHE / "fonts/usr/share/fonts/truetype/dejavu"
WHEELS = json.loads((HERE / "wheels.json").read_text())


def copy(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)
    dest.chmod(0o755 if src.stat().st_mode & 0o111 else 0o644)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def common(resources):
    app = resources / "app"
    engine = resources / "engine"
    for name in ("package.json", "bridge.cjs", "preload.cjs", "main.cjs"):
        copy(HERE / name, app / name)
    for name in (
        "index.html",
        "flutter_bootstrap.js",
        "main.dart.js",
        "canvaskit/canvaskit.js",
        "canvaskit/canvaskit.wasm",
    ):
        copy(WEB / name, app / "web" / name)
    assets = app / "web/assets"
    shutil.copytree(WEB / "assets", assets)
    manifest = assets / "FontManifest.json"
    fonts = json.loads(manifest.read_text())
    fonts.append({"family": "Georgia", "fonts": [{"asset": "fonts/DejaVuSerif.ttf"}]})
    fonts.append({"family": "DejaVuSans", "fonts": [{"asset": "fonts/DejaVuSans.ttf"}]})
    copy(FONTS / "DejaVuSans.ttf", assets / "fonts/DejaVuSans.ttf")
    manifest.write_text(json.dumps(fonts))
    copy(FONTS / "DejaVuSerif.ttf", assets / "fonts/DejaVuSerif.ttf")
    engine_files(engine)


def engine_files(engine):
    for name in ("DejaVuSerif", "DejaVuSerif-Italic", "DejaVuSans-Bold", "DejaVuSans"):
        copy(FONTS / (name + ".ttf"), engine / "fonts" / (name + ".ttf"))
    copy(
        CACHE / "fonts/usr/share/doc/fonts-dejavu-core/copyright",
        engine / "fonts/LICENSE.txt",
    )
    for name in (
        "desktop",
        "platforms",
        "voice",
        "export",
        "narrative",
        "lettres",
        "courrier",
        "languages",
        "rtl",
        "contraintes",
        "grammaire",
        "grounding",
        "consultation/__init__",
        "consultation/chapters",
        "consultation/history",
        "consultation/render",
        "consultation/writer",
    ):
        rel = Path("reports") / (name + ".py")
        copy(ROOT / rel, engine / rel)
    for prompt in (ROOT / "reports/prompts/lettres").glob("*.md"):
        copy(prompt, engine / prompt.relative_to(ROOT))
    copy(ROOT / "psychology/referential.json", engine / "psychology/referential.json")
    copy(ROOT / "psychology/verdict.py", engine / "psychology/verdict.py")


def rust_licenses(dest):
    crates = Path(os.environ["CARGO_HOME"]) / "registry/src"
    for pkg in tomllib.loads((ROOT / "Cargo.lock").read_text())["package"]:
        if "source" not in pkg:
            continue
        label = pkg["name"] + "-" + pkg["version"]
        for src in crates.glob("*/" + label):
            for f in [
                *src.glob("LICENSE*"),
                *src.glob("COPYING*"),
                src / "sqlcipher/LICENSE",
            ]:
                if f.is_file():
                    copy(f, dest / label / f.relative_to(src))


def libraries(resources, win):
    target = "x86_64-pc-windows-gnullvm" if win else "x86_64-unknown-linux-gnu"
    name = "psyche-importer" + (".exe" if win else "")
    target_dir = resources / "engine/target/release"
    copy(ROOT / "target" / target / "release" / name, target_dir / name)
    if win:
        copy(
            CACHE / "mingw64/bin/libcrypto-3-x64.dll",
            target_dir / "libcrypto-3-x64.dll",
        )
        copy(
            CACHE / "mingw64/share/licenses/openssl/LICENSE",
            target_dir / "LICENSE-OpenSSL",
        )
    else:
        copy(
            CACHE / "ssl/usr/share/doc/libssl-dev/copyright",
            target_dir / "LICENSE-OpenSSL",
        )
    rust_licenses(resources / "licences")
    py = next(CACHE.glob("cpython*windows*" if win else "cpython*linux*"))
    python_runtime(resources, py, "win_amd64/" if win else "manylinux_2_28_x86_64/")
    llama = resources / "llama"
    llama.mkdir()
    with tarfile.open(next(CACHE.glob("llama-b*-bin-ubuntu*.tar.gz"))) as tar:
        (llama / "LICENSE").write_bytes(tar.extractfile("llama-b13171/LICENSE").read())
        if not win:
            for info in tar:
                name = Path(info.name).name
                if (
                    name.startswith(
                        (
                            "libggml",
                            "libllama.",
                            "libllama-common.",
                            "libllama-completion-impl.",
                            "libmtmd.",
                        )
                    )
                    or name == "llama-completion"
                ):
                    if info.issym():
                        if Path(info.linkname).name != info.linkname:
                            raise ValueError(info.linkname)
                        (llama / name).symlink_to(info.linkname)
                    else:
                        (llama / name).write_bytes(tar.extractfile(info).read())
                        (llama / name).chmod(0o755)
    if win:
        with zipfile.ZipFile(next(CACHE.glob("llama-b*-bin-win*.zip"))) as z:
            for name in z.namelist():
                if name.startswith(("ggml", "llama-completion", "LICENSE")) or name in {
                    "llama.dll",
                    "llama-common.dll",
                    "libomp.dll",
                    "mtmd.dll",
                }:
                    z.extract(name, llama)


def package(out, win):
    platform = "Windows" if win else "Linux"
    tag = "AI-Psyche-" + platform + "-x64"
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / tag
        electron = next(
            CACHE.glob(
                "electron-*-win32-x64.zip" if win else "electron-*-linux-x64.zip"
            )
        )
        with zipfile.ZipFile(electron) as z:
            for info in z.infolist():
                if info.filename == "resources/default_app.asar":
                    continue
                f = Path(z.extract(info, base))
                if (info.external_attr >> 16) & stat.S_IXUSR:
                    f.chmod(0o755)
        exe = base / ("AI Psyche.exe" if win else "ai-psyche")
        (base / ("electron.exe" if win else "electron")).rename(exe)
        exe.chmod(0o755)
        common(base / "resources")
        libraries(base / "resources", win)
        copy(HERE / ("Windows.txt" if win else "Linux.txt"), base / "LIRE-MOI.txt")
        for file in base.rglob("*"):
            if file.is_symlink() and (
                not file.exists() or not file.resolve().is_relative_to(base.resolve())
            ):
                raise ValueError(file)
            if file.is_file() and (
                file.suffix.lower() in {".gguf", ".db", ".key", ".zip", ".pdf"}
                or file.name in {"patient.json", "historique.json", "controle.json"}
            ):
                raise ValueError(file)
            if file.is_file() and str(Path.home()).encode() in file.read_bytes():
                raise ValueError(f"Chemin de développement dans {file}")
        out.mkdir(parents=True, exist_ok=True)
        target = out / (tag + (".zip" if win else ".tar.gz"))
        if win:
            with zipfile.ZipFile(
                target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=5
            ) as z:
                for file in sorted(base.rglob("*")):
                    if file.is_file():
                        z.write(file, file.relative_to(tmp))
        else:

            def metadata(member):
                member.uid = member.gid = 0
                member.uname = member.gname = ""
                # L'archive ne contient que le logiciel. Un umask privé sur
                # le Mac de construction ne doit pas rendre les modules
                # illisibles pour un compte Linux distinct de l'installateur.
                if member.isdir():
                    member.mode = 0o755
                elif member.isfile():
                    member.mode = 0o755 if member.mode & stat.S_IXUSR else 0o644
                return member

            with tarfile.open(target, "w:gz", compresslevel=5) as z:
                z.add(base, arcname=tag, filter=metadata)
        print(digest(target), target.name, flush=True)


def python_runtime(resources, py, platform):
    win = platform == "win_amd64/"
    with tarfile.open(py) as tar:
        files = [
            f
            for f in tar
            if not any(
                s in f.name
                for s in (
                    "/share/terminfo/",
                    "/site-packages/pip",
                    "/test/",
                    "/__pycache__/",
                    "/idlelib/",
                    "/turtledemo/",
                    "/include/",
                )
            )
        ]
        tar.extractall(resources, members=files, filter="data")
    packages = (
        resources / "python" / ("Lib" if win else "lib/python3.12") / "site-packages"
    )
    for filename, checksum in WHEELS.items():
        if filename.startswith(("common/", platform)):
            wheel = CACHE / filename
            if digest(wheel) != checksum:
                raise ValueError(filename)
            with zipfile.ZipFile(wheel) as z:
                z.extractall(packages)


if __name__ == "__main__":
    package(Path(sys.argv[2]), {"windows": True, "linux": False}[sys.argv[1]])
