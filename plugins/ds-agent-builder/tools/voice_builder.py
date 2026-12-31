"""Lokaler Einstieg für das Profil Codex Voice Agent Builder."""

import argparse
import hashlib
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import BadZipFile

from connectors import CATALOG
from template_source import automation_directory


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("agent-builder", "dinko-umbau", "gespraechslage", "gespraechstraining", "voice-architektur", "werkzeugvertrag")
CHANNELS = {
    "telefon": "Teste Telefon-Audio mit dem vorgesehenen Telefonanschluss, Unterbrechen und Auflegen.",
    "browser": "Teste Mikrofonfreigabe, Unterbrechen und Wiederverbinden im vorgesehenen Browser.",
}
TEMPLATE_TOOLS = {"n8n-callback": "Optionales Werkzeug der Sprachvorlage",
                  "wissen-nachschlagen": "Werkzeug für Codex-Profil und Sprachvorlage"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def plan(args, roles, guide):
    integrations = []
    for name in dict.fromkeys(args.integration):
        if name in CATALOG:
            purpose, _ = CATALOG[name]
            integrations.append({"dienst": name, "stand": "Codex-Leseadapter vorhanden",
                                 "pruefen": f"{purpose}. Zugriff im Testkonto und Registrierung für den Anruf separat prüfen."})
        elif name in TEMPLATE_TOOLS:
            integrations.append({"dienst": name, "stand": TEMPLATE_TOOLS[name],
                                 "pruefen": guide["anbindungen"][name]})
        else:
            integrations.append({"dienst": name, "stand": "Planungsoption", "pruefen": guide["anbindungen"][name]})
    skills = ["agent-builder", "voice-architektur"]
    if integrations:
        skills.append("werkzeugvertrag")
    if args.gespraechslage:
        skills.append("gespraechslage")
    if args.dinko:
        skills.append("dinko-umbau")
    if args.training:
        skills.append("gespraechstraining")
    return {
        "ergebnis": "Bauplan", "auftrag": args.ziel, "rolle": args.role, "fachmethode": roles[args.role],
        "kanal": args.channel, "kanaltest": CHANNELS[args.channel], "audiovergleich": guide["audio"][args.prioritaet],
        "wissen": guide["wissen"][args.wissen], "anbindungen": integrations, "skills": skills,
        "bauinterview": ["Wer ruft an und wie soll die Person angesprochen werden?",
                         "Welche Rückfrage soll der Agent mitten im Gespräch auffangen?",
                         "Wann übernimmt ein Mensch und woran erkennst du den Erfolg?"],
        "abnahme": ["Eine Nebenfrage beantworten und zum offenen Anliegen zurückkehren.",
                    "Nach einer Unterbrechung die korrigierte Information verwenden.",
                    "Bei fehlendem Wissen oder einem Werkzeugfehler eine passende Übergabe anbieten."],
    }


def selftest():
    manifest = read_json(ROOT / ".codex-plugin/plugin.json")
    skill_dir = ROOT / manifest["skills"]
    for name in SKILLS:
        content = (skill_dir / name / "SKILL.md").read_text(encoding="utf-8")
        if not content.startswith(f"---\nname: {name}\n") or "\ndescription:" not in content.partition("\n---\n")[0]:
            raise ValueError(f"Skill-Kopf unvollständig: {name}")
    references = skill_dir / "werkzeugvertrag/references"
    upstream = read_json(references / "upstream.json")
    for name, info in upstream["files"].items():
        if hashlib.sha256((references / name).read_bytes()).hexdigest() != info["sha256"]:
            raise ValueError(f"ECC-Prüfsumme weicht ab: {name}")
    python = [sys.executable, "-B"]
    sample = subprocess.run([*python, __file__, "plan", "--role", "support", "--channel", "telefon",
                             "--integration", "airtable", "--integration", "n8n", "--dinko", "--gespraechslage", "--training"],
                            check=True, capture_output=True, text=True)
    result = json.loads(sample.stdout)
    if (set(result["skills"]) != set(SKILLS)
            or [row["stand"] for row in result["anbindungen"]] != ["Codex-Leseadapter vorhanden", "Planungsoption"]):
        raise ValueError("Bauplan ordnet Skills oder Anbindungen falsch zu.")
    roles = subprocess.check_output([*python, str(ROOT / "tools/builder.py"), "roles"], text=True)
    if not any(line.startswith("support:") for line in roles.splitlines()):
        raise ValueError("Profilgenerator konnte die Fachrolle Support nicht laden.")
    template_count = len(modules())
    training = subprocess.check_output([*python, str(ROOT / "tools/gespraechstraining.py"), "ableiten",
                                        str(ROOT / "fixtures/gespraechstraining/lernset.json")], text=True)
    if not json.loads(training).get("einheiten"):
        raise ValueError("Der synthetische Trainingsfall hat keine Übung erzeugt.")
    print(f'{manifest["version"]} · Codex Voice Agent Builder · Selbsttest bestanden')
    print(f'{len(SKILLS)} Skills: {", ".join(SKILLS)}')
    print(f'{template_count} Vorlagendateien im Modulkatalog. Bauplan, Rollen und Transkriptübung lokal geprüft.')
    print(f'ECC {upstream["version"]}: Anleitung und MIT-Lizenz geprüft.')


def modules():
    with automation_directory() as automation:
        template = automation / "voice_template"
        catalog = read_json(template / "modules.json")
        for filename in catalog:
            if not (template / filename).is_file():
                raise ValueError(f"Vorlagenmodul fehlt: {filename}")
        return catalog


def service_catalog(guide):
    access = {key: f"Codex-Leseadapter · {value[0]}" for key, value in CATALOG.items()}
    for key, value in guide["anbindungen"].items():
        access[key] = f"{TEMPLATE_TOOLS.get(key, 'Planungsoption')} · {value}"
    return {"module": modules(), "anbindungen": access}


def show_catalog(guide, port):
    if not 0 <= port <= 65535:
        raise ValueError("Der Port muss zwischen 0 und 65535 liegen.")
    with tempfile.TemporaryDirectory(prefix="ds-voice-ansicht-") as tmp:
        public = Path(tmp)
        for name in ("index.html", "ansicht.js", "style.css"):
            shutil.copyfile(ROOT / "oberflaeche" / name, public / name)
        data = json.dumps(service_catalog(guide), ensure_ascii=False)
        (public / "katalog.js").write_text(f"window.voiceBuilderCatalog = {data};\n", encoding="utf-8")
        handler = partial(SimpleHTTPRequestHandler, directory=tmp)
        with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
            print(f"http://127.0.0.1:{server.server_port}/ · Mit Strg+C beenden.", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


def main():
    if sys.version_info < (3, 11):
        raise ValueError("Python 3.11 oder neuer erforderlich.")
    roles = read_json(ROOT / "knowledge/rollen.json")
    guide = read_json(ROOT / "knowledge/voice-planung.json")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("plan", help="Bauinterview vorbereiten und nur einen Plan ausgeben")
    prepare.add_argument("--role", required=True, choices=sorted(roles))
    prepare.add_argument("--channel", required=True, choices=CHANNELS)
    prepare.add_argument("--ziel", default="Auftrag im Bauinterview klären")
    prepare.add_argument("--prioritaet", choices=guide["audio"], default="offen")
    prepare.add_argument("--wissen", choices=guide["wissen"], default="sitzung")
    prepare.add_argument("--integration", action="append", default=[], choices=sorted(CATALOG.keys() | guide["anbindungen"].keys()))
    prepare.add_argument("--gespraechslage", action="store_true", help="Verhaltensregeln pro Anruf mitplanen")
    prepare.add_argument("--dinko", action="store_true", help="Umbau des bestehenden Dinko-Agenten planen")
    prepare.add_argument("--training", action="store_true", help="Coaching und Agentenvergleich aus Transkripten planen")
    commands.add_parser("module", help="Wirkliche Quelldateien und Aufgabe der Sprachvorlage anzeigen")
    commands.add_parser("katalog", help="Module und Anbindungsrechte als JSON exportieren")
    view = commands.add_parser("ansicht", help="Die lokale Browseransicht über Loopback bereitstellen")
    view.add_argument("--port", type=int, default=8765)
    commands.add_parser("selftest", help="Skills, ECC-Herkunft und lokale Planungswerkzeuge prüfen")
    args = parser.parse_args()
    if args.command == "selftest":
        selftest()
    elif args.command == "module":
        for filename, purpose in modules().items():
            print(f"{filename} – {purpose}")
    elif args.command == "katalog":
        print(json.dumps(service_catalog(guide), ensure_ascii=False, indent=2))
    elif args.command == "ansicht":
        show_catalog(guide, args.port)
    else:
        print(json.dumps(plan(args, roles, guide), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, BadZipFile, subprocess.CalledProcessError) as exc:
        sys.exit(f"Voice Agent Builder abgebrochen: {exc}")
