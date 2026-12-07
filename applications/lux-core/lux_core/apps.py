"""Descoberta e execução de aplicativos instalados (.desktop, padrão freedesktop)."""
import configparser, glob, os, re, shlex, subprocess, threading

_FIELD_CODES = re.compile(r"%[fFuUdDnNickvm]")

CATEGORY_MAP = [  # (categoria freedesktop, nome exibido)
    ("Network", "Internet"), ("Office", "Escritório"), ("AudioVideo", "Multimídia"),
    ("Graphics", "Gráficos"), ("Development", "Desenvolvimento"), ("Game", "Jogos"),
    ("System", "Sistema"), ("Settings", "Configurações"), ("Utility", "Utilitários"),
]

def app_dirs():
    dirs = [os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "applications")]
    for d in (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":"):
        if d:
            dirs.append(os.path.join(d, "applications"))
    return dirs

def _lang_candidates(lang=None):
    """'pt_BR.UTF-8' -> ['pt_BR', 'pt'] (ordem de preferência do freedesktop)."""
    lang = (lang or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "").split(".")[0].split("@")[0]
    if not lang or lang in ("C", "POSIX"):
        return []
    return [lang, lang.split("_")[0]] if "_" in lang else [lang]

def _localized(entry, key, lang=None):
    for l in _lang_candidates(lang):
        v = entry.get(f"{key}[{l}]")
        if v:
            return v
    return entry.get(key, "")

def parse_desktop(path, lang=None):
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read(path, encoding="utf-8")
        e = cp["Desktop Entry"]
    except (KeyError, configparser.Error, UnicodeDecodeError, OSError):
        return None
    if e.get("Type") != "Application" or e.get("NoDisplay", "").lower() == "true" \
            or e.get("Hidden", "").lower() == "true" or not e.get("Exec"):
        return None
    try:                      # Exec malformado: ignora o app em vez de quebrar o Launchpad
        shlex.split(_FIELD_CODES.sub("", e["Exec"]))
    except ValueError:
        return None
    cats = [c for c in e.get("Categories", "").split(";") if c]
    group = next((label for key, label in CATEGORY_MAP if key in cats), "Outros")
    return {"id": os.path.basename(path), "name": _localized(e, "Name", lang) or os.path.basename(path),
            "comment": _localized(e, "Comment", lang), "exec": e["Exec"], "icon": e.get("Icon", ""),
            "terminal": e.get("Terminal", "").lower() == "true", "group": group, "path": path}

def list_apps(dirs=None, lang=None):
    seen, apps = set(), []
    for d in (dirs or app_dirs()):           # primeiro diretório vence (override do usuário)
        for p in sorted(glob.glob(os.path.join(d, "**", "*.desktop"), recursive=True)):
            a = parse_desktop(p, lang)
            if a and a["id"] not in seen:
                seen.add(a["id"]); apps.append(a)
    return sorted(apps, key=lambda a: a["name"].lower())

def search(apps, query):
    q = query.strip().lower()
    if not q:
        return apps
    def score(a):
        n = a["name"].lower()
        if n.startswith(q): return 0
        if q in n: return 1
        if q in a["comment"].lower() or q in a["id"].lower(): return 2
        return None
    scored = [(s, a) for a in apps if (s := score(a)) is not None]
    return [a for _, a in sorted(scored, key=lambda t: (t[0], t[1]["name"].lower()))]

def by_group(apps):
    groups = {}
    for a in apps:
        groups.setdefault(a["group"], []).append(a)
    return dict(sorted(groups.items()))

def exec_argv(app):
    argv = shlex.split(_FIELD_CODES.sub("", app["exec"]).replace("%%", "%"))
    if not argv:
        raise ValueError(f"Exec vazio em {app.get('id')}")
    if app["terminal"]:
        argv = ["x-terminal-emulator", "-e"] + argv
    return argv

def launch(app):
    """Abre o app em sessão própria e recolhe o processo ao terminar (sem zumbis)."""
    p = subprocess.Popen(exec_argv(app), start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    threading.Thread(target=p.wait, daemon=True).start()
    return p
