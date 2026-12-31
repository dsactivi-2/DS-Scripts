"""Lokale Entwicklungs- und Betriebswerkzeuge für den Engineering-Agenten."""

import argparse
import ast
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tomllib


MANIFEST_FIELDS = ("name", "description", "version")


def verify(directory):
    root = Path(subprocess.check_output(
        ["git", "-C", directory, "rev-parse", "--show-toplevel"], text=True).strip())
    files = subprocess.check_output(["git", "-C", root, "ls-files", "-z"]).split(b"\0")
    count = 0
    for name in filter(None, files):
        path = root / os.fsdecode(name)
        if path.is_symlink() or not path.is_file():
            continue
        try:
            if path.suffix == ".py":
                ast.parse(path.read_bytes(), str(path))
            elif path.suffix == ".json":
                json.loads(path.read_bytes())
            elif path.suffix == ".toml":
                with path.open("rb") as handle:
                    tomllib.load(handle)
            elif path.suffix == ".sh":
                subprocess.run(["bash", "-n", str(path)], check=True)
            elif path.suffix in {".js", ".cjs", ".mjs"}:
                subprocess.run(["node", "--check", str(path)], check=True)
            else:
                continue
        except FileNotFoundError as exc:
            if exc.filename in {"node", "bash"}:
                raise ValueError(f"Benötigtes Prüfwerkzeug fehlt: {exc.filename}") from exc
            raise
        except (ValueError, SyntaxError, OSError, subprocess.CalledProcessError) as exc:
            raise ValueError(f"{path.relative_to(root)}: {exc}") from exc
        count += 1
    if not count:
        raise ValueError("Keine unterstützten Dateien im Git-Index.")
    print(json.dumps({"repository": str(root), "syntax_checks": count}))


def validate_skill(skill):
    try:
        import yaml
    except ImportError as exc:
        raise ValueError("Die Plugin-Prüfung benötigt PyYAML (Ubuntu: python3-yaml).") from exc
    lines = skill.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"Frontmatter fehlt in {skill}")
    boundary = lines.index("---", 1)
    try:
        header = yaml.compose("\n".join(lines[1:boundary]), Loader=yaml.SafeLoader)
    except yaml.YAMLError as exc:
        raise ValueError(f"Ungültiges YAML in {skill}") from exc
    fields = {}
    if isinstance(header, yaml.MappingNode):
        for key, value in header.value:
            if isinstance(key, yaml.ScalarNode) and key.value in ("name", "description"):
                if key.value in fields:
                    raise ValueError(f"Doppeltes Skill-Feld '{key.value}' in {skill}")
                fields[key.value] = value.value if (isinstance(value, yaml.ScalarNode)
                                                    and value.tag == "tag:yaml.org,2002:str") else ""
    if (fields.get("name") != skill.parent.name or not fields.get("description", "").strip()
            or not any(line.strip() for line in lines[boundary + 1:])):
        raise ValueError(f"Skill-Metadaten oder Anweisungen fehlen in {skill}")


def read_manifest(path):
    try:
        manifest = json.loads(path.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError(f"{path}: Ungültiges UTF-8-JSON ({exc}).") from exc
    if not isinstance(manifest, dict):
        raise ValueError(f"{path}: Das Plugin-Manifest muss ein JSON-Objekt sein.")
    for key in MANIFEST_FIELDS:
        value = manifest.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{path}: Das Feld '{key}' benötigt einen nicht leeren Text.")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", manifest["name"]):
        raise ValueError(f"{path}: Das Feld 'name' erlaubt Kleinbuchstaben, Ziffern "
                         "und einzelne Bindestriche zwischen Namensteilen.")
    return manifest


def plugin(directory):
    codex, claude = (read_manifest(directory / folder / "plugin.json")
                     for folder in (".codex-plugin", ".claude-plugin"))
    for key in MANIFEST_FIELDS:
        if codex[key] != claude[key]:
            raise ValueError(f"Plugin-Manifeste widersprechen sich bei {key}.")
    skills = sorted((directory / "skills").glob("*/SKILL.md"))
    if not skills:
        raise ValueError("Keine Skills gefunden.")
    for skill in skills:
        validate_skill(skill)
    print(json.dumps({"name": codex["name"], "version": codex["version"], "skills": len(skills)}))


def quoted(value, *, command=False):
    if any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError("Steuerzeichen sind in systemd-Argumenten unzulässig.")
    value = value.replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%")
    return '"' + (value.replace("$", "$$") if command else value) + '"'


def unit(directory, argv):
    if argv[:1] == ["--"]:
        argv = argv[1:]
    if not argv or not Path(argv[0]).is_absolute() or not Path(argv[0]).is_file() or not os.access(argv[0], os.X_OK):
        raise ValueError("Als Befehl wird ein vorhandenes, ausführbares Programm mit absolutem Pfad benötigt.")
    directory = directory.resolve(strict=True)
    if not directory.is_dir():
        raise ValueError("Arbeitsverzeichnis fehlt.")
    workdir = str(directory)
    if any(ord(c) < 32 or ord(c) == 127 or c == "\\" for c in workdir):
        raise ValueError("Arbeitsverzeichnis enthält nicht unterstützte Sonderzeichen.")
    command_line = " ".join(quoted(word, command=True) for word in argv)
    print("[Unit]\nDescription=Projektprozess\nStartLimitIntervalSec=60\nStartLimitBurst=3\n")
    print("[Service]\nType=exec")
    print("WorkingDirectory=" + workdir.replace("%", "%%"))
    print("ExecStart=" + command_line)
    print("Restart=on-failure\nRestartSec=5\nNoNewPrivileges=yes\nUMask=0077")
    print("\n[Install]\nWantedBy=default.target")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("verify", "plugin"):
        sub.add_parser(name).add_argument("directory", type=Path)
    sub.add_parser("preflight")
    service = sub.add_parser("unit")
    service.add_argument("--directory", type=Path, required=True)
    service.add_argument("argv", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.action == "verify":
        verify(args.directory)
    elif args.action == "plugin":
        plugin(args.directory)
    elif args.action == "unit":
        unit(args.directory, args.argv)
    else:
        print(json.dumps({"system": platform.system(), "release": platform.release(),
                          "architecture": platform.machine(), "python": platform.python_version(),
                          "disk_free_bytes": shutil.disk_usage(".").free,
                          "tools": {tool: bool(shutil.which(tool)) for tool in
                                    ("git", "bash", "node", "systemctl", "ansible-playbook", "docker")}},
                         indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Abbruch: {exc}")
