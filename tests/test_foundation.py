import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FoundationTests(unittest.TestCase):
    def test_c_contract(self):
        source = """
#include "psyche.h"
#include "psyche.h"
_Static_assert(PSYCHE_ABI_VERSION == 1, "version");
uint32_t (*const version_query)(void) = psyche_abi_version;
"""
        subprocess.run(["cc", "-std=c11", "-Werror", "-fsyntax-only",
                        "-Icontracts", "-x", "c", "-"], cwd=ROOT,
                       input=source, text=True, check=True)

    def test_private_artifacts_ignored(self):
        for path in ["private/chat.json", "data/patient.json", "test.gguf",
                     "patient.sqlite-wal", ".env.local", "archive.zip"]:
            with self.subTest(path=path):
                subprocess.run(["git", "check-ignore", "--no-index", "-q", path],
                               cwd=ROOT, check=True)

    def test_readme_links_resolve(self):
        import re
        links = re.findall(r'\[[^\]]+\]\(([^)]+)\)', (ROOT / "README.md").read_text())
        self.assertTrue(links)
        for link in links:
            if link.startswith("https://"):
                continue
            self.assertTrue((ROOT / link).is_file(), link)
