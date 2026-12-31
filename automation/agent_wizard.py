#!/usr/bin/env python3
"""Modulare Sprachagenten für LiveKit Cloud erstellen, versionieren und bereitstellen."""

import argparse
import fcntl
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from wizard_common import ask, event, execute, run

TEMPLATE = Path(__file__).with_name("voice_template")
FIELDS = {
    "name": "Anzeigename",
    "persona": "Rolle/Persona",
    "address": "Anrede (du oder Sie)",
    "style": "Gesprächsstil",
    "product": "Produkt",
    "goal": "Gesprächsziel",
    "stt": "LiveKit-Inference-Spracherkennungsmodell",
    "llm": "LiveKit-Inference-Sprachmodell",
    "tts": "LiveKit-Inference-Sprachsynthese inklusive Stimme",
}
HORMONE_ROLES = ("aus", "verkauf", "support", "recruiting", "individuell")
WHEEL = "voice_hormones-0.3.1-py3-none-any.whl"
FILES = ("agent.py", "Dockerfile", "requirements.txt")


def slug(value):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", value):
        raise ValueError("Kennung: 1–63 Kleinbuchstaben, Ziffern oder Bindestriche.")
    return value


def validate(p):
    slug(p["id"])
    if p.get("gespraechsrolle", "aus") not in HORMONE_ROLES:
        raise ValueError("Unbekannte Gesprächsrolle.")
    if p.get("gespraechsrolle") == "individuell":
        import tomllib

        try:
            from voice_hormones.profile import HormoneProfile
        except ImportError as exc:
            raise ValueError("Für individuelle Profile zuerst das mitgelieferte voice-hormones-Wheel installieren.") from exc
        raw = p.get("hormonprofil_toml")
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("Für individuell fehlt die bestätigte TOML-Profildatei.")
        custom = HormoneProfile.from_dict(tomllib.loads(raw))
        if custom.language != "de":
            raise ValueError("Der deutschsprachige Wizard benötigt ein deutsches Hormonprofil.")
    for field in (*FIELDS, "knowledge"):
        if not isinstance(p.get(field), str) or not p[field].strip():
            raise ValueError("Pflichtmodul fehlt: " + field)
    if p["address"] not in {"du", "Sie"}:
        raise ValueError("Anrede muss du oder Sie sein.")
    for field in ("llm", "tts", "stt"):
        if "/" not in p[field] or any(c.isspace() for c in p[field]):
            raise ValueError(
                f"{field}: Anbieter/Modell aus dem LiveKit-Inference-Katalog angeben."
            )
    if ":" not in p["tts"] or not p["tts"].split(":")[-1]:
        raise ValueError("TTS braucht Anbieter/Modell:Stimmkennung.")
    if len(p["knowledge"]) > 16000:
        raise ValueError(
            "Für dieses Profil maximal 16.000 Zeichen Produktwissen verwenden."
        )


def build(root, profile):
    validate(profile)
    files = {name: (TEMPLATE / name).read_bytes() for name in FILES}
    if profile.get("gespraechsrolle", "aus") != "aus":
        files[WHEEL] = (TEMPLATE / WHEEL).read_bytes()
        files["requirements.txt"] += f"\n./{WHEEL}\n".encode()
        files["Dockerfile"], count = re.subn(
            rb"^COPY[ \t]+requirements\.txt[ \t]+\./?[ \t]*(?=\r?$)",
            f"COPY requirements.txt {WHEEL} ./".encode(), files["Dockerfile"], flags=re.MULTILINE
        )
        if count != 1:
            raise ValueError("Dockerfile braucht genau eine COPY-Anweisung für requirements.txt und das Hormon-Wheel.")
    files["profile.json"] = (
        json.dumps(profile, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
    ).encode()
    manifest = {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}
    version = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    parent = root / "builds" / slug(profile["id"])
    parent.mkdir(parents=True, exist_ok=True)
    target = parent / version
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=parent) as tmp:
            stage = Path(tmp) / "build"
            stage.mkdir()
            for name, data in files.items():
                (stage / name).write_bytes(data)
            stage.rename(target)
    if set(p.name for p in target.iterdir()) != set(files) or any(
        (target / k).is_symlink() or (target / k).read_bytes() != v
        for k, v in files.items()
    ):
        raise ValueError("Build-Inhalt weicht von der Version ab: " + str(target))
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=("new", "edit", "check", "build", "login", "deploy"),
        nargs="?",
    )
    parser.add_argument("--root", type=Path, default=Path("voice-projects"))
    parser.add_argument("--id")
    parser.add_argument("--from-profile", type=Path)
    parser.add_argument("--knowledge", type=Path)
    for key in FIELDS:
        parser.add_argument("--" + key)
    parser.add_argument("--project", help="Gespeicherter LiveKit-CLI-Projektalias")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--gespraechsrolle", choices=HORMONE_ROLES)
    parser.add_argument("--hormonprofil", type=Path, help="Freigegebenes individuelles TOML-Profil übernehmen")
    args = parser.parse_args()
    action = ask(args.action, "Aktion: new, edit, check, build, login oder deploy")
    if action == "login":
        run(["lk", "cloud", "auth"])
        event("LiveKit-Anmeldung abgeschlossen.")
        return
    if action not in {"new", "edit", "check", "build", "deploy"}:
        raise ValueError("Unbekannte Aktion.")
    ident = slug(ask(args.id, "Agentenkennung"))
    root = args.root.resolve()
    path = root / "profiles" / (ident + ".json")
    if action in {"new", "edit"}:
        if action == "edit" and args.from_profile:
            raise ValueError("--from-profile nur beim Anlegen verwenden.")
        previous = path.read_bytes() if action == "edit" else None
        p = (
            json.loads(previous)
            if previous
            else (
                json.loads(args.from_profile.read_text()) if args.from_profile else {}
            )
        )
        if args.hormonprofil and args.gespraechsrolle not in (None, "individuell"):
            raise ValueError("--hormonprofil benötigt die Rolle individuell.")
        if args.hormonprofil:
            p["gespraechsrolle"] = "individuell"
        elif args.gespraechsrolle:
            p["gespraechsrolle"] = args.gespraechsrolle
        elif sys.stdin.isatty():
            p["gespraechsrolle"] = ask(None, "Gesprächsrolle (aus, verkauf, support, recruiting, individuell)", p.get("gespraechsrolle", "aus"))
        if p.get("gespraechsrolle") == "individuell":
            source = args.hormonprofil
            if source is None and not p.get("hormonprofil_toml"):
                source = Path(ask(None, "Pfad zur freigegebenen Hormonprofil-TOML"))
            if source is not None:
                if not source.is_file():
                    raise ValueError("Hormonprofil muss eine vorhandene TOML-Datei sein.")
                p["hormonprofil_toml"] = source.read_text(encoding="utf-8")
        else:
            p.pop("hormonprofil_toml", None)
        old_product = p.get("product")
        for key, label in FIELDS.items():
            value = getattr(args, key)
            if not value and sys.stdin.isatty():
                value = ask(None, label, p.get(key, ""))
            elif not value and not p.get(key):
                value = ask(None, label)
            if value:
                p[key] = value
        p["id"] = ident
        if args.knowledge:
            p["knowledge"] = args.knowledge.read_text(encoding="utf-8")
        elif not p.get("knowledge") or (old_product and p["product"] != old_product):
            p["knowledge"] = Path(ask(None, "Pfad zur Wissensdatei")).read_text(
                encoding="utf-8"
            )
        validate(p)
        path.parent.mkdir(parents=True, exist_ok=True)
        with (path.parent / (ident + ".lock")).open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if previous is None:
                with path.open("x", encoding="utf-8") as f:
                    json.dump(p, f, ensure_ascii=False, indent=2)
            else:
                if path.read_bytes() != previous:
                    raise ValueError("Profil parallel geändert. Erneut öffnen.")
                build(root, json.loads(previous))
                with tempfile.NamedTemporaryFile(
                    mode="w", dir=path.parent, delete=False
                ) as f:
                    json.dump(p, f, ensure_ascii=False, indent=2)
                Path(f.name).replace(path)
        event("Profil gespeichert: " + str(path))
        return
    p = json.loads(path.read_text())
    validate(p)
    if p["id"] != ident:
        raise ValueError("Kennung und Dateiname stimmen nicht überein.")
    if action == "check":
        event(
            "Pflichtmodule und Modellbezeichner geprüft. Modellfreischaltung separat im Zielprojekt testen."
        )
        return
    target = build(root, p)
    event("Verifizierter Build: " + str(target))
    if action == "build":
        return
    project = slug(ask(args.project, "LiveKit-Projektalias"))
    state = root / "deployments" / project / ident
    event(f"Deployziel {project}, Agent {ident}, Build {target.name}")
    if not args.apply:
        print("Vorschau. Veröffentlichung mit --apply.")
        return
    state.mkdir(parents=True, exist_ok=True)
    with (state / "deploy.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        binding = state / "livekit.toml"
        pending = state / "create.pending"
        if pending.exists() and not binding.exists():
            raise ValueError(
                "Frühere Anlage unbestätigt. LiveKit prüfen und livekit.toml über lk agent config wiederherstellen. Nach bestätigter Nichtanlage create.pending entfernen."
            )
        with tempfile.TemporaryDirectory(dir=state) as tmp:
            stage = Path(tmp)
            for file in target.iterdir():
                shutil.copyfile(file, stage / file.name)
            cmd = "deploy" if binding.exists() else "create"
            if binding.exists():
                shutil.copyfile(binding, stage / binding.name)
            else:
                pending.touch(exist_ok=False)
            try:
                run(["lk", "--project", project, "agent", cmd], cwd=stage)
            finally:
                if (stage / binding.name).is_file():
                    shutil.copyfile(stage / binding.name, binding)
            if not binding.exists():
                raise ValueError(
                    "LiveKit lieferte keine Projektbindung. Registrierung prüfen."
                )
            pending.unlink(missing_ok=True)
            run(["lk", "--project", project, "agent", "status"], cwd=stage)
            (state / "last-submitted").write_text(target.name + "\n")
            event(
                "Deployment übertragen und Status abgefragt. Audio-Smoke-Test separat durchführen."
            )


if __name__ == "__main__":
    execute(main)
