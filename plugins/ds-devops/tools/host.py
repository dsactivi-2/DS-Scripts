"""Plant oder konfiguriert einen neuen Ubuntu-Server mit systemd."""
import argparse
import fcntl
import ipaddress
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile


def install_config(path, content):
    target = Path(path)
    if target.is_symlink():
        raise ValueError(f"Symbolischer Verweis am Konfigurationsziel: {target}")
    if target.exists():
        original = target.read_text(encoding="utf-8")
        if original == content:
            return None
        if not original.startswith("# ds-devops\n"):
            raise ValueError(f"Fremde Datei gefunden: {target}")
    target.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent, delete=False) as tmp:
        try:
            tmp.write(content)
            tmp.flush()
            os.fchmod(tmp.fileno(), 0o644)
            saved = os.fstat(tmp.fileno())
            os.replace(tmp.name, target)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    return saved


def port(value):
    n = int(value)
    if not 1 <= n <= 65535:
        raise argparse.ArgumentTypeError("Port muss zwischen 1 und 65535 liegen.")
    return str(n)


def install_fail2ban_jail(content):
    config = Path("/etc/fail2ban")
    jail = Path("jail.d/90-ds-devops.local")
    with tempfile.TemporaryDirectory() as tmp:
        staged = Path(tmp) / "fail2ban"
        shutil.copytree(config, staged)
        install_config(staged / jail, content)
        subprocess.run(["fail2ban-client", "-c", str(staged), "-t"], check=True)
    target = config / jail
    # Gleichzeitige Assistenten koordinieren ihre Veröffentlichung und eventuelle Rücknahme.
    lock = os.open(config, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            previous = Path(tmp) / "previous"
            if target.exists():
                os.link(target, previous, follow_symlinks=False)
            installed = install_config(target, content)
            try:
                subprocess.run(["fail2ban-client", "-c", str(config), "-t"], check=True)
            except (OSError, subprocess.CalledProcessError):
                current = target.lstat() if target.exists() else None
                if (installed is not None and current is not None and os.path.samestat(current, installed)
                        and current.st_mtime_ns == installed.st_mtime_ns):
                    if previous.exists():
                        os.replace(previous, target)
                    else:
                        target.unlink()
                raise
    finally:
        os.close(lock)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--admin-net", required=True, type=ipaddress.ip_network)
    p.add_argument("--ssh-port", type=port, default="22")
    p.add_argument("--allow", action="append", default=[], metavar="NETZ,PORT,tcp|udp")
    p.add_argument("--fail2ban", action="store_true")
    p.add_argument("--log-days", type=int, default=30)
    p.add_argument("--log-mib", type=int, default=512)
    p.add_argument("--apply", action="store_true")
    p.add_argument("--console-verified", action="store_true", help="Unabhängigen Konsolenzugang geprüft")
    a = p.parse_args()
    if a.admin_net.prefixlen == 0 or not 1 <= a.log_days <= 3650 or not 16 <= a.log_mib <= 65536:
        raise ValueError("Admin-Netz oder Journal-Grenzen ungeeignet.")
    rules = [(str(a.admin_net), a.ssh_port, "tcp")]
    for item in a.allow:
        net, number, proto = item.split(",")
        if proto not in {"tcp", "udp"}:
            raise ValueError("Protokoll muss tcp oder udp sein.")
        rules.append((str(ipaddress.ip_network(net)), port(number), proto))
    print("SSH und weitere eingehende Freigaben:", rules, flush=True)
    print(f"UFW: eingehend sperren, definierte Freigaben ergänzen. Journal: {a.log_days} Tage, {a.log_mib} MiB.")
    print("Tägliche Ubuntu-Sicherheitsupdates, ohne automatischen Neustart. Fail2ban:", a.fail2ban)
    if not a.apply:
        return
    if os.geteuid() or not a.console_verified:
        raise ValueError("Root und geprüfter separater Konsolenzugang erforderlich.")
    if 'ID=ubuntu' not in Path('/etc/os-release').read_text().splitlines():
        raise ValueError("Dieser Host-Assistent unterstützt Ubuntu mit systemd.")
    ssh = os.environ.get("SSH_CONNECTION", "").split()
    if ssh and (len(ssh) != 4 or ipaddress.ip_address(ssh[0]) not in a.admin_net or ssh[3] != a.ssh_port):
        raise ValueError("Laufende SSH-Verbindung passt nicht zur geplanten Freigabe.")
    def run(*cmd):
        subprocess.run(cmd, check=True)
    run("sshd", "-t")
    ports = subprocess.check_output(["sshd", "-T"], text=True).splitlines()
    if f"port {a.ssh_port}" not in ports:
        raise ValueError("SSH-Port passt nicht zur effektiven sshd-Konfiguration.")
    run("apt-get", "update")
    run("apt-get", "install", "-y", "ufw", "unattended-upgrades", *(["fail2ban"] if a.fail2ban else []))
    for net, number, proto in rules:
        run("ufw", "allow", "from", net, "to", "any", "port", number, "proto", proto)
    run("ufw", "default", "deny", "incoming")
    run("ufw", "--force", "enable")
    run("ufw", "status", "verbose")
    install_config("/etc/systemd/journald.conf.d/80-ds-devops.conf",
                   f"# ds-devops\n[Journal]\nSystemMaxUse={a.log_mib}M\nRuntimeMaxUse={a.log_mib}M\nMaxRetentionSec={a.log_days}day\n")
    run("systemctl", "restart", "systemd-journald")
    install_config("/etc/apt/apt.conf.d/90ds-devops", '# ds-devops\nAPT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\nUnattended-Upgrade::Automatic-Reboot "false";\n')
    run("systemctl", "enable", "--now", "apt-daily.timer", "apt-daily-upgrade.timer")
    if a.fail2ban:
        install_fail2ban_jail(
            f"# ds-devops\n[sshd]\nenabled = true\nbackend = systemd\nport = {a.ssh_port}\nignoreip = 127.0.0.1/8 ::1 {a.admin_net}\n")
        run("systemctl", "enable", "--now", "fail2ban")
        run("systemctl", "restart", "fail2ban")
        run("fail2ban-client", "status", "sshd")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, argparse.ArgumentTypeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Servereinrichtung abgebrochen: {exc}")
