import os
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

from scripts.pin_sources import ORG, mirror_main, prepare_mirrors, sources


class PinSourcesTests(unittest.TestCase):
    def test_only_matching_pins_can_use_credentials(self):
        project = tomllib.loads(f"""
            [project.urls]
            docs = "{ORG}docs"
            [tool.uv.sources]
            # git = "{ORG}comment"
            Demo_Core = [
                {{ git = "{ORG}core", marker = "sys_platform == 'linux'" }},
                {{ git = "{ORG}other", marker = "sys_platform != 'linux'" }},
            ]
            example = {{ git = "{ORG}example" }}
            local = {{ path = "../local" }}
        """)
        sha = "a" * 40
        lock = {
            "package": [
                {"name": "demo-core", "source": {"git": f"{ORG}core?branch=main#{sha}"}},
                {"name": "unrelated", "source": {"git": f"{ORG}other#{sha}"}},
                {"name": "example", "source": {"git": f"{ORG}example#short"}},
                {"name": "old", "source": {"git": f"{ORG}stale#{sha}"}},
            ]
        }
        packages, pins = sources(project, lock)
        self.assertEqual(packages, ["demo-core", "example"])
        self.assertEqual(
            pins,
            {
                ORG + "core": {sha},
                ORG + "other": set(),
                ORG + "example": set(),
                ORG + "stale": set(),
            },
        )

    def test_longer_public_url_wins_over_private_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "gitconfig"
            private = ORG + "widgets"
            public = private + "-tools"
            target = "file:///mirrors/widgets.git"
            subprocess.run(
                ["git", "config", "--file", config, f"url.{target}.insteadOf", private],
                check=True,
            )
            prepare_mirrors({public: set()}, Path(tmp))
            for url, expected in [(public, public), (private, target)]:
                resolved = subprocess.check_output(
                    ["git", "ls-remote", "--get-url", url],
                    env={**os.environ, "GIT_CONFIG_GLOBAL": str(config)},
                    text=True,
                )
                self.assertEqual(resolved.strip(), expected)

    def test_private_pin_must_belong_to_main(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            mirror = Path(tmp) / "mirror.git"
            subprocess.run(["git", "init", "-q", "-b", "main", source], check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Test",
                    "-c",
                    "user.email=test@example.org",
                    "commit",
                    "--no-gpg-sign",
                    "--allow-empty",
                    "-qm",
                    "Initial",
                ],
                cwd=source,
                check=True,
            )
            sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True)
            mirror_main(source.as_uri(), mirror, {sha.strip()})
            with self.assertRaisesRegex(SystemExit, "locked revision"):
                mirror_main(source.as_uri(), mirror, {"0" * 40})
