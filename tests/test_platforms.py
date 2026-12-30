"""Contrats multiplateformes sur un bureau fictif."""

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reports.platforms import data_dir, executable, infer_process, lock_file


class PlatformTests(unittest.TestCase):
    def test_directories(self):
        home = Path.home() / "exemple"
        self.assertEqual(
            data_dir("win32", {"LOCALAPPDATA": str(home / "Local")}, home),
            home / "Local/AI Psyche",
        )
        self.assertEqual(
            data_dir("darwin", {}, home), home / "Library/Application Support/AI Psyche"
        )
        self.assertEqual(
            data_dir("linux", {"XDG_DATA_HOME": "relatif"}, home),
            home / ".local/share/ai-psyche",
        )
        self.assertEqual(
            data_dir("linux", {"XDG_DATA_HOME": str(home / "XDG")}, home),
            home / "XDG/ai-psyche",
        )
        self.assertEqual(executable("outil", "win32"), "outil.exe")
        self.assertEqual(executable("outil", "linux"), "outil")

    def test_windows_prompt_and_cleanup(self):
        prompt = "Je t’écoute.\nCréation, précision, sincérité."
        cmd = [
            "llama.exe",
            "--offline",
            "--json-schema",
            '{"type":"string"}',
            "-f",
            "/dev/stdin",
        ]
        paths = []

        def check(args, **opts):
            self.assertNotIn("/dev/stdin", args)
            self.assertIn("--offline", args)
            for key, expected in [("-f", prompt), ("--json-schema-file", cmd[3])]:
                path = Path(args[args.index(key) + 1])
                self.assertEqual(path.read_bytes(), expected.encode())
                paths.append(path)
            raise subprocess.TimeoutExpired("llama", 600)

        with (
            patch("reports.platforms.subprocess.run", side_effect=check),
            self.assertRaises(subprocess.TimeoutExpired),
        ):
            infer_process(cmd, prompt, "win32")
        self.assertEqual(len(paths), 2)
        self.assertFalse(any(f.exists() for f in paths))

    def test_posix_stdin(self):
        args = ["llama", "--offline", "-f", "/dev/stdin"]
        with patch("reports.platforms.subprocess.run") as run:
            infer_process(args, "Sélection", "linux")
            self.assertEqual(run.call_args.args[0], args)
            self.assertEqual(run.call_args.kwargs["input"], "Sélection".encode())
            self.assertEqual(run.call_args.kwargs["timeout"], 1800)
            infer_process(args, "Sélection", "darwin")
            self.assertEqual(run.call_args.kwargs["timeout"], 600)

    def test_windows_grammar_uses_a_temporary_utf8_file(self):
        grammar = 'root ::= "écriture"'
        args = ["llama.exe", "--offline", "--grammar", grammar, "-f", "/dev/stdin"]
        paths = []

        def verify(command, **kwargs):
            path = Path(command[command.index("--grammar-file") + 1])
            self.assertEqual(path.read_text(encoding="utf-8"), grammar)
            paths.append(path)

        with patch("reports.platforms.subprocess.run", side_effect=verify):
            infer_process(args, "Bonjour", "win32")
        self.assertFalse(paths[0].exists())

    def test_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bureau.lock"
            with path.open("a") as first, path.open("a") as other:
                lock_file(first)
                with self.assertRaises(OSError):
                    lock_file(other)
            with path.open("a") as second:
                lock_file(second)
