"""Pflegt die generierten Bereiche und lokalen Plugin-Kataloge aus dem Git-Inventar."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

START = "<!-- repo-inventar:start -->"
END = "<!-- repo-inventar:ende -->"
MANIFEST_FIELDS = ("name", "description", "version")


def section(path, entries):
    old = path.read_text(encoding="utf-8")
    if START in old or END in old:
        if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
            raise ValueError(f"Ungültige Inventarmarkierungen in {path}")
        before, rest = old.split(START)
        _, after = rest.split(END)
    else:
        before, after = old.rstrip() + "\n\n", "\n"
    return before + "\n".join([START, "## Inventar aus Git", "", *entries, END]) + after


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Änderungen nur melden")
    args = parser.parse_args()
    files = sorted(Path(s) for s in subprocess.check_output(
        ["git", "ls-files", "-z"]).decode().split("\0") if s and Path(s).is_file() and not Path(s).is_symlink())
    def policy(p):
        return p.suffix.lower() == ".md" and (
            p.stem.lower() in {"policy", "policies", "security"} or "policies" in p.parts)
    targets = {p for p in files if len(p.parts) == 1 and (p.name in {"README.md", "AGENTS.md", "CLAUDE.md"} or policy(p))}
    targets.update(p for p in files if p.parts[0] == "policies" and policy(p))
    entries = [f"- `{p}`" for p in files if policy(p) or p.suffix in {".sh", ".py", ".js", ".yml", ".yaml"}
               or p.name in {"SKILL.md", "plugin.json", "Dockerfile", "requirements.txt"}
               or (p.parts[0] == "plugins" and p.suffix == ".md" and {"agents", "knowledge"} & set(p.parts))]
    outputs = {}
    skill_indices = {}
    manifests = [p for p in files if len(p.parts) == 4 and p.parts[0] == "plugins" and p.parts[2:] == (".codex-plugin", "plugin.json")]
    for p in manifests:
        plugin = p.parents[1]
        if plugin / ".codex-plugin/inventory.enabled" not in files:
            continue
        meta = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(meta, dict):
            raise ValueError(f"{p} muss ein JSON-Objekt enthalten.")
        for key in MANIFEST_FIELDS:
            if not isinstance(meta.get(key), str) or not meta[key].strip():
                raise ValueError(f"{p}: Pflichtfeld '{key}' braucht einen nichtleeren Text.")
        if meta["name"] != plugin.name:
            raise ValueError(f"Name und Plugin-Verzeichnis weichen ab: {p}")
        skills = [s for s in files if s.is_relative_to(plugin / "skills") and s.name == "SKILL.md"]
        if not skills:
            raise ValueError(f"Kein SKILL.md in {plugin}")
        targets.update(skills)
        if plugin / ".codex-plugin/inventory.compact" in files:
            own_index = [f"- `{s.parent.name}`" for s in skills]
            skill_indices.update({s: own_index for s in skills})
            for name in ("AGENTS.md", "CLAUDE.md"):
                skill_indices[plugin / name] = own_index
        targets.update(s for s in files if s.is_relative_to(plugin) and
                       (s.name in {"README.md", "AGENTS.md", "CLAUDE.md"} or policy(s)
                        or (s.parent == plugin / "agents" and s.suffix == ".md")))
        mirror = plugin / ".claude-plugin/plugin.json"
        if mirror.resolve() != Path.cwd() / mirror:
            raise ValueError(f"Unsicheres Plugin-Ziel: {mirror}")
        payload = json.loads(mirror.read_text(encoding="utf-8")) if mirror.exists() else {}
        payload.update({key: meta[key] for key in MANIFEST_FIELDS})
        outputs[mirror] = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    for p in targets:
        outputs[p] = section(p, skill_indices.get(p, entries))
    for codex, path in [(True, ".agents/plugins/marketplace.json"), (False, ".claude-plugin/marketplace.json")]:
        p = Path(path)
        if not p.is_file() or p.with_name("inventory.enabled") not in files:
            continue
        if p.resolve() != Path.cwd() / p:
            raise ValueError(f"Unsicherer Katalogpfad: {p}")
        catalog = json.loads(p.read_text(encoding="utf-8"))
        existing = {item["name"]: item for item in catalog["plugins"]}
        plugins = []
        for manifest in manifests:
            plugin = manifest.parents[1]
            if plugin / ".codex-plugin/inventory.enabled" not in files:
                if plugin.name in existing:
                    plugins.append(existing.pop(plugin.name))
                continue
            item = existing.get(plugin.name, {}).copy()
            item.update(name=plugin.name, source={"source": "local", "path": f"./{plugin}"} if codex else f"./{plugin}")
            if codex:
                item.setdefault("policy", {"installation": "AVAILABLE", "authentication": "ON_INSTALL"})
                item.setdefault("category", "Developer Tools")
            plugins.append(item)
        for item in existing.values():
            source = item.get("source")
            local = source.get("path") if isinstance(source, dict) and source.get("source") == "local" else source
            if local != "./plugins/" + item["name"]:
                if any(entry["name"] == item["name"] for entry in plugins):
                    raise ValueError(f"Namenskonflikt mit bestehendem Katalogeintrag: {item['name']}")
                plugins.append(item)
        catalog["plugins"] = plugins
        outputs[p] = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    dirty = [p for p, value in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != value]
    for p in dirty:
        print(p)
        if not args.check:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(outputs[p], encoding="utf-8")
    return int(args.check and bool(dirty))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as exc:
        sys.exit(f"Inventarabgleich abgebrochen: {exc}")
