"""Vergleicht das veröffentlichte ECC-Paket mit einem Git-Commit, ohne ECC auszuführen."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile


ROOT = Path(__file__).resolve().parents[1]
PIN = ROOT / "plugins/ds-agent-builder/skills/werkzeugvertrag/references/upstream.json"
MAIN = "e6e43109fa6c1226ccdfa479bb968d3fa311b21e"
SKILL = re.compile(r"skills/([^/]+)/SKILL\.md\Z")
SURFACES = {
    ".agents/plugins/marketplace.json", ".mcp.json", "hooks/codex-hooks.json",
    "scripts/hooks/plugin-hook-bootstrap.js", "scripts/hooks/session-start-bootstrap.js",
    "assets/ecc-icon.svg", "assets/hero.png", "LICENSE",
}
SOURCES = {
    "werkzeugvertrag": ["skills/agent-harness-construction/SKILL.md"],
    "modul-regression": ["skills/module-regression/SKILL.md", "skills/module-regression/templates/REGRESSION.example.md",
                         "skills/change-impact/SKILL.md"],
    "mcp-pruefung": ["skills/mcp-dependency-review/SKILL.md"],
    "sprachkosten": ["skills/cost-aware-llm-pipeline/SKILL.md"],
    "profil-selbsttest": ["skills/skill-host-compat/SKILL.md"],
}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args])


def release_tree(archive, pin):
    files = {}
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha512").digest()
        if "sha512-" + base64.b64encode(digest).decode() != pin["integrity"]:
            raise ValueError("ECC-Release weicht vom festgehaltenen npm-Integritätswert ab.")
        stream.seek(0)
        selected = {path for paths in SOURCES.values() for path in paths}
        with tarfile.open(fileobj=stream, mode="r:gz") as release:
            for entry in release:
                name = entry.name.removeprefix("package/")
                if (not entry.name.startswith("package/") or not entry.isfile() or
                        not (SKILL.fullmatch(name) or name.startswith(".codex-plugin/") or name in selected | SURFACES)):
                    continue
                if name in files:
                    raise ValueError(f"Doppelter Paketpfad: {name}")
                files[name] = release.extractfile(entry).read()
    return files


def compare(repo, archive, commit, details=False):
    if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", commit):
        raise ValueError("Für den Vergleich ist eine vollständige Commit-ID erforderlich.")
    if git(repo, "cat-file", "-t", commit).strip() != b"commit":
        raise ValueError("Die angegebene ID bezeichnet keinen Commit.")
    pin = json.loads(PIN.read_text(encoding="utf-8"))
    release = release_tree(archive, pin)
    paths = git(repo, "ls-tree", "-r", "-z", commit).decode().split("\0")
    blobs = {}
    for row in filter(None, paths):
        info, path = row.split("\t", 1)
        mode, _, oid = info.split()
        if mode in {"100644", "100755"}:
            blobs[path] = oid
    hash_type = git(repo, "rev-parse", "--show-object-format").decode().strip()

    def equal(path):
        if path not in release or path not in blobs:
            return False
        data = release[path]
        git_blob = f"blob {len(data)}\0".encode() + data
        return hashlib.new(hash_type, git_blob).hexdigest() == blobs[path]

    def status(path):
        if path not in release:
            return "nur_main"
        if path not in blobs:
            return "nur_release"
        return "identisch" if equal(path) else "geaendert"

    def main_bytes(path):
        return git(repo, "cat-file", "blob", blobs[path])

    old_skills = {m[1] for p in release if (m := SKILL.fullmatch(p))}
    new_skills = {m[1] for p in blobs if (m := SKILL.fullmatch(p))}
    changed = {name for name in old_skills & new_skills if not equal(f"skills/{name}/SKILL.md")}
    manifest = ".codex-plugin/plugin.json"
    surfaces = SURFACES | {p for p in release.keys() | blobs.keys() if p.startswith(".codex-plugin/")}
    selected = {}
    for capability, files in SOURCES.items():
        selected[capability] = {
            path: {"release_sha256": hashlib.sha256(release[path]).hexdigest() if path in release else None,
                   "main_sha256": hashlib.sha256(main_bytes(path)).hexdigest() if path in blobs else None}
            for path in files
        }
    result = {
        "repository": "https://github.com/dsactivi-2/ECC", "commit": commit, "release": pin["version"],
        "tarball": pin["tarball"], "integrity": pin["integrity"],
        "manifest_version": {"release": json.loads(release[manifest])["version"],
                             "main": json.loads(main_bytes(manifest))["version"]},
        "oberflaechen": {p: status(p) for p in sorted(surfaces) if p in release or p in blobs},
        "katalog": {"release": len(old_skills), "main": len(new_skills), "nur_main": len(new_skills - old_skills),
                    "nur_release": len(old_skills - new_skills), "geaendert": len(changed),
                    "identisch": len(old_skills & new_skills) - len(changed)},
        "quellen": selected,
    }
    if details:
        result["skillnamen"] = {"nur_main": sorted(new_skills - old_skills),
                                "nur_release": sorted(old_skills - new_skills), "geaendert": sorted(changed)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="Lokaler ECC-Git-Checkout")
    parser.add_argument("--release", type=Path, required=True, help="Originales npm-Archiv ecc-universal-2.2.3.tgz")
    parser.add_argument("--commit", default=MAIN, help="Vollständige Git-ID des zu prüfenden ECC-Stands")
    parser.add_argument("--details", action="store_true", help="Auch Namen der unterschiedlichen Skills ausgeben")
    args = parser.parse_args()
    print(json.dumps(compare(args.repo, args.release, args.commit, args.details), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, tarfile.TarError, subprocess.CalledProcessError) as error:
        sys.exit(f"ECC-Vergleich abgebrochen: {error}")
