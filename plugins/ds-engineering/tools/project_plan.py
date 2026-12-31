"""Geführte Projektplanung mit unveränderlichen Revisionsnamen und lokalem Issue-Tracker."""
import argparse
from contextlib import contextmanager
from datetime import date
import fcntl
import json
import os
import re
from pathlib import Path
import sys
import tempfile
import unicodedata

TYPES = {
    "Skript": "Ein lokales Skript eignet sich für einen klaren Arbeitsschritt mit Eingabe und Ergebnis.",
    "Workflow": "Ein Workflow eignet sich für Ereignisse, mehrere Schritte und wiederholbare Übergaben.",
    "Dienst": "Ein Dienst eignet sich für dauerhaft erreichbare Funktionen und braucht Betriebsüberwachung.",
}
FIELDS = {
    "name": "Wie heißt das Projekt?",
    "goal": "Was möchtest du erreichen und für wen?",
    "kind": "Welche Form passt zu deinem Vorhaben?",
    "flow": "Welche Eingabe kommt woher und welches Ergebnis geht wohin?",
    "tools": "Welche Werkzeuge oder Schnittstellen sind vorgesehen?",
    "server": "Wo soll es laufen? Ein lokaler Rechner ist ebenfalls möglich.",
    "acceptance": "Woran erkennst du konkret, dass der Ablauf funktioniert?",
    "reason": "Warum passt diese Lösung besser als die erwogene Alternative?",
}
TASKS = {
    "Skript": "Fehlende Eingabe und wiederholte Ausführung testen.",
    "Workflow": "Übergaben, Wiederholung nach Abbruch und Schutz vor doppelter Verarbeitung testen.",
    "Dienst": "Start, Gesundheitsprüfung, Neustart und Wiederherstellung testen.",
}
CURRENT = "planung/AKTUELL.md"


def validate(data):
    if not isinstance(data, dict) or set(data) != set(FIELDS):
        raise ValueError("Benötigte Profilfelder: " + ", ".join(FIELDS))
    choices = {str(i): kind for i, kind in enumerate(TYPES, 1)}
    if type(data["kind"]) is int:
        data = {**data, "kind": str(data["kind"])}
    for k, v in data.items():
        if (not isinstance(v, str) or len(v) > 2000 or not v.strip()
                or any(not c.isprintable() and unicodedata.category(c) != "Zs" for c in v)):
            raise ValueError(f"{k}: Bitte einen einzeiligen Text mit maximal 2000 Zeichen angeben.")
    data = {k: data[k].strip() for k in FIELDS}
    data["kind"] = choices.get(data["kind"], data["kind"])
    if data["kind"] not in TYPES:
        raise ValueError("Projektart wählen: " + ", ".join(TYPES))
    return data


def interview(old):
    answers = {}
    for key, question in FIELDS.items():
        if key == "kind":
            for number, (name, hint) in enumerate(TYPES.items(), 1):
                print(f"{number}. {name} – {hint}")
        default = old.get(key, "")
        answer = input(f"{question} [{default}] ")
        answers[key] = default if all(unicodedata.category(c) == "Zs" for c in answer) else answer
    return validate(answers)


def revision_name(number):
    return f"v{number:04d}"


def pointer(number):
    version = revision_name(number)
    return f"# Aktuelle Planung\n\n[Projektplan {version}]({version}/README.md)\n"


def load(root):
    plan = root / "planung"
    current = root / CURRENT
    if plan.is_symlink() or current.is_symlink():
        raise ValueError("Planungsverzeichnis und Versionszeiger müssen im Projekt liegen.")
    if not current.is_file():
        raise ValueError("Kein initialisiertes Projekt mit planung/AKTUELL.md gefunden.")
    match = re.fullmatch(r"# Aktuelle Planung\n\n\[Projektplan v(\d+)\]\(v\1/README.md\)\n", current.read_text(encoding="utf-8"))
    if not match:
        raise ValueError("Versionszeiger verändert. Bitte den letzten gültigen Stand wiederherstellen.")
    revision = int(match[1])
    profile = plan / revision_name(revision) / "profil.json"
    if profile.resolve() != profile:
        raise ValueError("Das Planungsprofil muss im Versionsordner liegen.")
    return revision, validate(json.loads(profile.read_text(encoding="utf-8")))


def pages(data, old, number):
    kind = data["kind"]
    version = revision_name(number)
    diff = [f"- **{FIELDS[k]}** {old[k]} → {data[k]}" for k in data if k in old and old[k] != data[k]]
    history = f"[Vorheriger Stand](../{revision_name(number-1)}/README.md)" if old else "Erster Planungsstand."
    task = TASKS[kind]
    changes = "\n".join(diff) if old else "Erstplanung auf Basis des Interviews."
    files = {
        "README.md": f"# {data['name']} · {version}\n\n{data['goal']}\n\n## Inhaltsverzeichnis\n\n- [Architektur](architektur.md)\n- [Entscheidungsprotokoll](ADR.md)\n- [Abnahme und Aufgaben](abnahme.md)\n- [Laufender Issue-Tracker](../../ISSUES.md)\n\n{history}\n",
        "architektur.md": f"# Architektur\n\nZiel: {data['goal']}\n\nAblauf: {data['flow']}\n\nProjektart: {kind}\n\nWerkzeuge und Schnittstellen: {data['tools']}\n\nAusführungsort: {data['server']}\n",
        "ADR.md": f"# ADR {number:04d} · {data['name']}\n\nPlanungsstand vom {date.today().isoformat()}.\n\n## Kontext und Entscheidung\n\n{data['goal']}\n\nGeplant ist ein Projekt vom Typ {kind} mit {data['tools']} auf {data['server']}.\n\n## Abwägung\n\n{data['reason']}\n\n## Konsequenzen\n\n{task}\n\n## Änderungen\n\n{changes}\n",
        "abnahme.md": f"# Abnahme · {version}\n\n- [ ] Ablauf mit Beispieldaten ausführen: {data['flow']}\n- [ ] Abnahmekriterium nachweisen: {data['acceptance']}\n- [ ] {task}\n- [ ] Befund und offene Punkte im [Issue-Tracker](../../ISSUES.md) eintragen.\n",
        "profil.json": json.dumps(data, ensure_ascii=False, indent=2) + "\n",
    }


    if kind == "Dienst":
        files["betrieb.md"] = (
            f"# Betriebsplan für {data['server']}\n\n"
            f"- [ ] Zugänge und Konfiguration für {data['tools']} im Zielsystem prüfen.\n"
            "- [ ] Dienst mit begrenzten Rechten starten und Gesundheit nach Neustart prüfen.\n"
            "- [ ] Letzten funktionierenden Stand und Schritte zur Wiederherstellung dokumentieren.\n"
        )
        files["README.md"] += "\n[Betriebsplan](betrieb.md)\n"
    elif kind == "Workflow":
        files["uebergaben.md"] = (
            f"# Übergaben\n\n{data['flow']}\n\n"
            f"- [ ] Eingabe und Ergebnis je Schnittstelle in {data['tools']} vergleichen.\n"
            "- [ ] Mit derselben Eingabe zweimal ausführen und doppelte Aktionen prüfen.\n"
            "- [ ] Einen unterbrochenen Lauf mit Testdaten fortsetzen.\n"
        )
        files["README.md"] += "\n[Übergaben prüfen](uebergaben.md)\n"
    return files


@contextmanager
def locked(directory):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def write_version(root, old, data, number):
    plan = root / "planung"
    plan.mkdir(exist_ok=True)
    dest = plan / revision_name(number)
    files = pages(data, old, number)
    with tempfile.TemporaryDirectory(dir=plan) as tmp:
        stage = Path(tmp) / "revision"
        stage.mkdir()
        for name, content in files.items():
            (stage / name).write_text(content, encoding="utf-8")
        if dest.exists() or dest.is_symlink():
            raise ValueError(f"Versionsordner bereits vorhanden. Inhalt prüfen: {dest}")
        new_pointer = Path(tmp) / "AKTUELL.md"
        new_pointer.write_text(pointer(number), encoding="utf-8")
        stage.rename(dest)
        try:
            new_pointer.replace(root / CURRENT)
        except OSError:
            dest.rename(stage)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "update"])
    parser.add_argument("directory", type=Path)
    parser.add_argument("--answers", type=Path, help="JSON mit Antworten oder geänderten Feldern")
    parser.add_argument("--apply", action="store_true", help="Plan schreiben")
    args = parser.parse_args()
    root = args.directory.absolute()
    if root.is_symlink():
        raise ValueError("Ziel ist ein symbolischer Link.")
    root = root.resolve()
    new = args.action == "init"
    if new and root.exists():
        raise ValueError("Der neue Projektordner muss einen freien Namen haben.")
    number, old = (0, {}) if new else load(root)
    if args.answers:
        patch = json.loads(args.answers.read_text(encoding="utf-8"))
        if not isinstance(patch, dict):
            raise ValueError("Die Antwortdatei muss ein JSON-Objekt enthalten.")
        data = validate({**old, **patch})
    else:
        data = interview(old)
    if old == data:
        print("Planung ist aktuell.")
        return
    print(f"{root} · {revision_name(number + 1)}")
    for k in data:
        if data[k] != old.get(k):
            print(f"{FIELDS[k]} {old[k] + ' → ' if k in old else ''}{data[k]}")
    print("Neue Dateien: " + ", ".join(pages(data, old, number + 1)))
    if not args.apply and (args.answers or input("Plan jetzt speichern? [j/N] ").lower() not in {"j", "ja"}):
        print("Vorschau beendet.")
        return
    if new:
        with locked(root.parent), tempfile.TemporaryDirectory(dir=root.parent) as tmp:
            if root.exists() or root.is_symlink():
                raise ValueError("Der Zielordner wurde zwischenzeitlich angelegt.")
            project = Path(tmp) / "projekt"
            project.mkdir()
            (project / "README.md").write_text(f"# Projektübersicht\n\n[Aktuelle Planung]({CURRENT}) · [Issue-Tracker](ISSUES.md)\n", encoding="utf-8")
            (project / "ISSUES.md").write_text(f"# Issue-Tracker\n\n- [ ] #1 Ablauf umsetzen: {data['flow']}\n- [ ] #2 Abnahme belegen: {data['acceptance']}\n\nWeitere Aufgaben und Status hier pflegen. Revisionsbezogene Checklisten stehen in der [aktuellen Planung](planung/AKTUELL.md).\n", encoding="utf-8")
            write_version(project, old, data, 1)
            project.rename(root)
    else:
        with locked(root):
            if load(root) != (number, old):
                raise ValueError("Planung wurde parallel geändert. Vorschau erneut starten.")
            write_version(root, old, data, number + 1)
    print(f"Gespeichert: {root / CURRENT}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, EOFError, KeyboardInterrupt) as exc:
        sys.exit(f"Planung abgebrochen: {exc or 'Eingabe beendet'}")
