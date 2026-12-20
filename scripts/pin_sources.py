"""Prepare uv upgrades and Git mirrors outside the consumer checkout."""

import re
import subprocess
import sys
import tomllib
from pathlib import Path

ORG = "https://github.com/cavi-ai/"


def sources(project: dict, lock: dict) -> tuple[list[str], dict[str, set[str]]]:
    """Upgrade every declared Git package. Authenticate only existing, matching pins."""
    declared = set()
    for name, source in project["tool"]["uv"]["sources"].items():
        for entry in source if isinstance(source, list) else [source]:
            if "git" in entry:
                if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
                    raise ValueError("Invalid Git package name")
                declared.add((re.sub(r"[-_.]+", "-", name).lower(), entry["git"]))
    pins = {url: set() for _, url in declared}
    for package in lock["package"]:
        if git := package["source"].get("git"):
            source, _, sha = git.partition("#")
            url = source.partition("?")[0]
            pins.setdefault(url, set())
            if (package["name"], url) in declared and re.fullmatch("[0-9a-f]{40}", sha):
                pins[url].add(sha)
    return sorted({name for name, _ in declared}), pins


def public(url: str) -> bool:
    return (
        subprocess.run(
            ["git", "-c", "credential.helper=", "ls-remote", url, "HEAD"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ).returncode
        == 0
    )


def mirror_main(url: str, mirror: Path, revisions: set[str]) -> None:
    if not mirror.exists():
        result = subprocess.run(
            [
                "git",
                "-c",
                "credential.helper=!gh auth git-credential",
                "clone",
                "--bare",
                "--single-branch",
                "--branch",
                "main",
                "--no-tags",
                url,
                str(mirror),
            ],
            stderr=subprocess.DEVNULL,
        )
        if result.returncode:
            sys.exit("::error::The consumer token cannot read a locked Git source")
    for sha in revisions:
        if subprocess.run(
            ["git", "-C", mirror, "merge-base", "--is-ancestor", sha, "HEAD"],
            stderr=subprocess.DEVNULL,
        ).returncode:
            sys.exit("::error::Private Git source does not contain the locked revision on main")


def prepare_mirrors(pins: dict[str, set[str]], mirrors: Path) -> None:
    config = mirrors / "gitconfig"
    config.touch()
    for url, revisions in pins.items():
        if not url.startswith(ORG):
            continue
        repo = url.removeprefix(ORG).removesuffix(".git")
        if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*", repo):
            continue
        # Git applies the longest insteadOf prefix once. An identity rule keeps a
        # longer public repository name from matching a shorter private one.
        target = url
        if revisions and not public(url):
            mirror = mirrors / f"{repo}.git"
            mirror_main(url, mirror, revisions)
            target = f"file:///mirrors/{mirror.name}"
        subprocess.run(
            ["git", "config", "--file", config, "--add", f"url.{target}.insteadOf", url],
            check=True,
        )


def main(consumer: Path, mirrors: Path) -> None:
    with (
        (consumer / "pyproject.toml").open("rb") as project,
        (consumer / "uv.lock").open("rb") as lock,
    ):
        packages, pins = sources(tomllib.load(project), tomllib.load(lock))
    if not packages:
        sys.exit("::error::No Git sources to pin in this consumer")
    prepare_mirrors(pins, mirrors)
    print(*packages, sep="\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
