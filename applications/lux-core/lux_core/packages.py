"""Backends reais da LUX Store: APT e Flatpak. Nada é simulado: tudo chama as ferramentas do sistema.
O parâmetro `runner` existe só para testes; em produção usa subprocess."""
import subprocess

def _run(argv):
    return subprocess.run(argv, capture_output=True, text=True, timeout=120)

class Apt:
    name = "apt"
    def search(self, q, runner=_run):
        r = runner(["apt-cache", "search", "--names-only", q])
        out = []
        for line in r.stdout.splitlines():
            pkg, _, desc = line.partition(" - ")
            out.append({"backend": "apt", "id": pkg.strip(), "description": desc.strip()})
        return out
    def install_cmd(self, pkg):   return ["pkexec", "apt-get", "install", "-y", pkg]
    def remove_cmd(self, pkg):    return ["pkexec", "apt-get", "remove", "-y", pkg]
    def update_cmd(self):         return ["pkexec", "sh", "-c", "apt-get update && apt-get upgrade -y"]

class Flatpak:
    name = "flatpak"
    def search(self, q, runner=_run):
        r = runner(["flatpak", "search", "--columns=application,name,description", q])
        out = []
        for line in r.stdout.splitlines():
            parts = line.split("\t")
            if len(parts) >= 2:
                out.append({"backend": "flatpak", "id": parts[0].strip(), "name": parts[1].strip(),
                            "description": parts[2].strip() if len(parts) > 2 else ""})
        return out
    def install_cmd(self, app):   return ["flatpak", "install", "-y", "flathub", app]
    def remove_cmd(self, app):    return ["flatpak", "uninstall", "-y", app]
    def update_cmd(self):         return ["flatpak", "update", "-y"]

BACKENDS = {"apt": Apt(), "flatpak": Flatpak()}
