"""Prüft Cluster-Eingaben für shell/cluster.sh vor der Einrichtung eines Knotens."""
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys


def trusted(path, *, directory=False, mode=None):
    """Prüfe den Pfad einschließlich seiner Eltern ohne symbolischen Verweisen zu folgen."""
    for entry in [*reversed(path.parents), path]:
        info = entry.lstat()
        is_directory = directory or entry != path
        right_type = stat.S_ISDIR(info.st_mode) if is_directory else stat.S_ISREG(info.st_mode)
        if not right_type or info.st_uid != 0 or info.st_mode & 0o022:
            raise ValueError(f"Pfad muss root gehören und vor fremden Schreibzugriffen geschützt sein: {entry}")
        if entry == path and mode is not None and stat.S_IMODE(info.st_mode) != mode:
            raise ValueError(f"Konfiguration muss Modus {mode:04o} haben: {path}")


def trusted_executable(candidate):
    if not candidate.is_absolute():
        raise ValueError("Ein absoluter Binärpfad ist erforderlich.")
    trusted(candidate.parent, directory=True)
    if candidate.is_symlink() and candidate.lstat().st_uid != 0:
        raise ValueError(f"Binärverweis muss root gehören: {candidate}")
    binary = candidate.resolve(strict=True)
    trusted(binary)
    if not re.fullmatch(r"/[a-zA-Z0-9_./-]+", str(binary)) or not os.access(binary, os.X_OK):
        raise ValueError(f"Ungeeignete ausführbare Datei: {binary}")
    return binary


def verified_binary(candidate, expected):
    binary = trusted_executable(candidate)
    output = subprocess.check_output([str(binary), "--version"], text=True)
    match = re.match(r"^k3s version ([^\s]+)(?:\s|$)", output)
    if not match:
        raise ValueError("K3s-Version in der Ausgabe nicht erkennbar.")
    if match[1] != expected:
        raise ValueError(f"Installierte K3s-Version {match[1]} weicht vom erwarteten Release {expected} ab.")
    return binary


def yaml_documents(path):
    try:
        import yaml
    except ImportError as exc:
        raise ValueError("Für die Konfigurationsprüfung wird python3-yaml benötigt.") from exc
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or not info.st_mode & 0o444:
        raise ValueError(f"Konfiguration ist keine lesbare reguläre Datei: {path}")
    try:
        with path.open(encoding="utf-8-sig") as handle:
            return list(yaml.safe_load_all(handle))
    except (UnicodeError, yaml.YAMLError) as exc:
        raise ValueError(f"Ungültiges YAML: {path}") from exc


def k3s_config(config, role, apply):
    directory = config.with_name(config.name + ".d")
    if apply:
        trusted(config, mode=0o600)
    try:
        directory.lstat()
    except FileNotFoundError:
        paths = [config]
    else:
        if apply:
            trusted(directory, directory=True)
        paths = [config, *sorted(path for path in directory.iterdir() if path.name.endswith(".yaml"))]
    options = {}
    for path in paths:
        if apply and path != config:
            trusted(path)
        docs = yaml_documents(path)
        if not docs or docs == [None]:
            continue
        if len(docs) != 1 or not isinstance(docs[0], dict):
            raise ValueError(f"K3s-Konfiguration muss eine YAML-Zuordnung enthalten: {path}")
        values = docs[0]
        for key in ("cluster-init", "server", "token-file", "token"):
            if key + "+" in values:
                raise ValueError(f"K3s-Einzelwert {key} mit seinem vollständigen Wert angeben.")
            if key in values:
                options[key] = values[key]
    init = str(options.get("cluster-init", False)).lower()
    if init not in {"true", "false"}:
        raise ValueError("cluster-init braucht einen booleschen Wert.")
    if role == "first":
        if init != "true":
            raise ValueError("Erste Control Plane braucht cluster-init: true.")
    elif init == "true":
        raise ValueError("Beitrittsknoten darf keinen Cluster initialisieren.")
    else:
        if not isinstance(options.get("server"), str) or not options["server"].strip():
            raise ValueError("Serveradresse für den Beitritt fehlt.")
        if not any(isinstance(options.get(k), str) and options[k].strip() for k in ("token-file", "token")):
            raise ValueError("Beitritt braucht token-file oder token.")


def kubeadm_config(config, role, apply):
    if apply:
        trusted(config, mode=0o600)
    docs = [doc for doc in yaml_documents(config) if isinstance(doc, dict)]
    if role == "first":
        if not any(doc.get("kind") in {"InitConfiguration", "ClusterConfiguration"} for doc in docs):
            raise ValueError("Erste Control Plane braucht eine InitConfiguration oder ClusterConfiguration.")
    else:
        joins = [doc for doc in docs if doc.get("kind") == "JoinConfiguration"]
        if len(joins) != 1:
            raise ValueError("Beitrittsknoten braucht eine JoinConfiguration.")
        control = joins[0].get("controlPlane") is not None
        if control != (role == "control"):
            raise ValueError("controlPlane muss zur Beitrittsrolle passen.")
    privileged = os.geteuid() == 0
    search = "/usr/sbin:/usr/bin:/usr/local/sbin:/usr/local/bin:/sbin:/bin" if privileged else None
    candidate = shutil.which("kubeadm", path=search)
    if candidate is None:
        raise ValueError("kubeadm-Binary fehlt.")
    binary = trusted_executable(Path(candidate)) if privileged else Path(candidate).absolute()
    # stdout ist dem geprüften Pfad für den nachfolgenden Aufruf durch die Shell vorbehalten.
    subprocess.run([str(binary), "config", "validate", "--config", str(config)], stdout=sys.stderr, check=True)
    return binary


if __name__ == "__main__":
    try:
        action, path, *args = sys.argv[1:]
        if action == "binary":
            print(verified_binary(Path(path), args[0]))
        else:
            config = Path(path).absolute()
            role, apply = args[0], args[1] == "--apply"
            if action == "kubeadm":
                print(kubeadm_config(config, role, apply))
            elif action == "k3s":
                k3s_config(config, role, apply)
            else:
                raise ValueError("Unbekannte Clusterprüfung.")
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Clusterprüfung fehlgeschlagen: {exc}")
