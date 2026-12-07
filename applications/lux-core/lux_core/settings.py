"""Configurações persistentes do LUX OS (JSON em ~/.config/lux/settings.json)."""
import json, os, tempfile
from copy import deepcopy

DEFAULTS = {
    "profile": "glass",              # "glass" | "performance"
    "theme": "light",                # "light" | "dark"
    "wallpaper": "",
    "dock": {"position": "bottom", "icon_size": 48, "autohide": False,
             "favorites": ["thunar.desktop", "xfce4-terminal.desktop", "firefox-esr.desktop"]},
    "topbar": {"show_battery": True, "show_clock_seconds": False},
    "default_apps": {"browser": "", "terminal": "xfce4-terminal"},
    "icons": {"theme": "lux"},
    "animations": {"enabled": True, "speed": 1.0},
    "energy": {"mode": "balanced", "screen_off_minutes": 10},
    "startup": {"apps": []},
}

# validadores por caminho; devolvem True se o valor é aceitável
VALIDATORS = {
    "profile": lambda v: v in ("glass", "performance"),
    "theme": lambda v: v in ("light", "dark"),
    "dock.position": lambda v: v in ("bottom", "left", "right"),
    "dock.icon_size": lambda v: isinstance(v, int) and not isinstance(v, bool) and 16 <= v <= 128,
    "dock.autohide": lambda v: isinstance(v, bool),
    "animations.enabled": lambda v: isinstance(v, bool),
    "animations.speed": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and 0.25 <= v <= 3.0,
    "energy.mode": lambda v: v in ("balanced", "power-saver", "performance"),
    "energy.screen_off_minutes": lambda v: isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 240,
}

def _lookup(data, path):
    node = data
    parts = path.split(".")
    for p in parts[:-1]:
        node = node[p]
    return node, parts[-1]

def set_value(data, path, value):
    """Altera uma chave existente (ex.: 'dock.icon_size'). Levanta KeyError/ValueError se inválido."""
    node, key = _lookup(data, path)
    if key not in node:
        raise KeyError(path)
    check = VALIDATORS.get(path)
    if check and not check(value):
        raise ValueError(f"valor inválido para {path}: {value!r}")
    node[key] = value
    return data

def sanitize(data):
    """Troca por o padrão qualquer valor inválido/ausente (ex.: arquivo editado à mão)."""
    for path, check in VALIDATORS.items():
        d_node, key = _lookup(DEFAULTS, path)
        try:
            node, _ = _lookup(data, path)
            ok = key in node and check(node[key])
        except (KeyError, TypeError):
            ok = False
        if not ok:
            parent = data
            for p in path.split(".")[:-1]:
                if not isinstance(parent.get(p), dict):
                    parent[p] = {}
                parent = parent[p]
            parent[key] = deepcopy(d_node[key])
    return data

def config_path():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "lux", "settings.json")

def _merge(base, over):
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base

def load(path=None):
    path = path or config_path()
    data = deepcopy(DEFAULTS)
    try:
        with open(path, encoding="utf-8") as f:
            _merge(data, json.load(f))
        sanitize(data)
    except FileNotFoundError:
        pass
    except (json.JSONDecodeError, OSError):
        # arquivo corrompido: preserva uma cópia e volta aos padrões
        try:
            os.replace(path, path + ".corrupt")
        except OSError:
            pass
    return data

def save(data, path=None):
    """Escrita atômica: nunca deixa o arquivo pela metade."""
    path = path or config_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
