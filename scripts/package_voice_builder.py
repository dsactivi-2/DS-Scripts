"""Erstellt die reproduzierbare, eigenständig nutzbare ZIP des Codex Voice Agent Builders."""

import argparse
import errno
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo


REPO = Path(__file__).resolve().parents[1]
PLUGIN = Path("plugins/ds-agent-builder")
START = "<!-- repo-inventar:start -->"
END = "<!-- repo-inventar:ende -->"
GUIDES = {"voice-builder-profil.md", "ecc-im-voice-builder.md", "agent-wizard.md", "ADR-0002-voice-builder.md",
          "n8n-rueckruf.md", "gespraechstraining.md", "wissenstest.md",
          "modulpruefung.md", "mcp-pruefung.md", "sprachkosten.md"}


def portable_file(path):
    if path.is_relative_to(PLUGIN):
        name = path.relative_to(PLUGIN)
        if name.parts[0] == "skills":
            return Path(".agents") / name
        if (name.parts[0] in {"tools", "knowledge", "shell", "fixtures", "integrations", "oberflaeche", "decisions"}
                or name.as_posix() in {"AGENTS.md", "CLAUDE.md", "ISSUES.md"}):
            return name
    if path.parts[:2] == ("automation", "voice_template") or str(path) in (
            "automation/agent_wizard.py", "automation/profile_import.py", "automation/wizard_common.py"):
        return path
    if path.parent == Path("docs") and path.name in GUIDES:
        return Path("README.md") if path.name == "voice-builder-profil.md" else path
    return None


def strip_inventory(content, source):
    if START not in content and END not in content:
        return content
    keep = []
    inside = False
    for part in re.split(f"({re.escape(START)}|{re.escape(END)})", content):
        if part == START and not inside:
            inside = True
        elif part == END and inside:
            inside = False
        elif part in (START, END):
            raise ValueError(f"Ungültige Inventarmarkierungen: {source}")
        elif not inside:
            keep.append(part)
    if inside:
        raise ValueError(f"Inventar unvollständig: {source}")
    return "".join(keep).rstrip() + "\n"


def package(resources_only=False):
    manifest = json.loads((REPO / PLUGIN / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    folder = "Codex-Voice-Agent-Builder-" + manifest["version"]
    manifest["skills"] = "./.agents/skills/"
    payload = {".codex-plugin/plugin.json": (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()}
    claude = json.loads((REPO / PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    claude["skills"] = manifest["skills"]
    payload[".claude-plugin/plugin.json"] = (json.dumps(claude, ensure_ascii=False, indent=2) + "\n").encode()
    market = {"name": "ds-voice-builder-local", "interface": {"displayName": "Codex Voice Agent Builder"},
              "plugins": [{"name": manifest["name"], "source": {"source": "local", "path": "./"},
                           "category": "Developer Tools", "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}}]}
    payload[".agents/plugins/marketplace.json"] = (json.dumps(market, ensure_ascii=False, indent=2) + "\n").encode()
    listed = subprocess.check_output(["git", "-C", REPO, "ls-files", "-z"]).decode().split("\0")
    if resources_only:
        payload = {}
    for source in sorted(Path(name) for name in listed if name):
        dest = portable_file(source)
        if dest is None or (resources_only and dest.parts[0] != "automation"):
            continue
        path = REPO / source
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Kein regulärer Paketinhalt: {source}")
        data = path.read_bytes()
        if dest.name in {"AGENTS.md", "CLAUDE.md", "SKILL.md"}:
            data = strip_inventory(data.decode("utf-8"), source).encode("utf-8")
        payload[dest.as_posix()] = data
    required = {"automation/voice_template/modules.json", "automation/profile_import.py", "automation/agent_wizard.py"}
    if not resources_only:
        required.update({"AGENTS.md", "CLAUDE.md", "ISSUES.md", "README.md", "tools/voice_builder.py", "shell/voice-builder.sh",
                         "decisions/ADR-0003-ecc-builder-skills.md", "knowledge/ecc-vergleich.json",
                         ".agents/skills/werkzeugvertrag/references/ECC-LICENSE"})
    if required - payload.keys():
        raise ValueError(f"Unvollständiges Profil im Git-Index: {sorted(required - payload.keys())}")
    if not resources_only:
        catalog = subprocess.check_output([sys.executable, "-B", str(REPO / PLUGIN / "tools/voice_builder.py"), "katalog"])
        payload["oberflaeche/katalog.js"] = b"window.voiceBuilderCatalog = " + catalog.strip() + b";\n"
    stream = io.BytesIO()
    with ZipFile(stream, "w", compression=ZIP_STORED) as archive:
        for name, data in sorted(payload.items()):
            info = ZipInfo(name if resources_only else folder + "/" + name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            archive.writestr(info, data)
    name = f"Sprachvorlage-{manifest['version']}" if resources_only else folder
    return name + ".zip", stream.getvalue()


def publish_archive(target, data):
    """Veröffentlicht erst die vollständige Datei und bewahrt vorhandene Versionen."""
    target.parent.mkdir(parents=True, exist_ok=True)
    if os.path.lexists(target):
        return
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".voice-builder-") as directory:
        staged = Path(directory) / target.name
        staged.write_bytes(data)
        staged.chmod(0o644)
        try:
            if os.name == "nt":
                # Unter Windows schlägt rename bei einem vorhandenen Ziel fehl.
                staged.rename(target)
                return
            os.link(staged, target)
            return
        except FileExistsError:
            return
        except OSError as exc:
            if os.name == "nt" or exc.errno not in {errno.ENOTSUP, errno.EOPNOTSUPP, errno.ENOSYS, errno.EXDEV, errno.EPERM}:
                raise
        # Auf Unix-Dateisystemen ohne Hardlinks veröffentlichen parallele Aufrufe
        # unter derselben Verzeichnissperre. Der Kernel löst sie auch nach einem Abbruch.
        import fcntl
        descriptor = os.open(target.parent, os.O_RDONLY)
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX)
            if not os.path.lexists(target):
                staged.rename(target)
        finally:
            os.close(descriptor)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--plugin-resources", action="store_true", help="Vorlagen für die Installation aus dem Git-Katalog")
    parser.add_argument("--check", action="store_true", help="Ausgelieferten Stand mit Neubau vergleichen")
    args = parser.parse_args()
    name, data = package(args.plugin_resources)
    directory = args.output_dir or (REPO / PLUGIN / "resources" if args.plugin_resources else REPO / "downloads")
    target = directory / name
    if not args.check:
        publish_archive(target, data)
    if not target.exists():
        raise ValueError(f"Archiv fehlt: {target}. Erzeuge es mit demselben Aufruf ohne --check.")
    if not target.is_file() or target.read_bytes() != data:
        raise ValueError(f"Archiv enthält einen anderen Stand: {target}. Veröffentlichte Version erhalten, neue Version vergeben.")
    print(target)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Paketprüfung abgebrochen: {exc}")
