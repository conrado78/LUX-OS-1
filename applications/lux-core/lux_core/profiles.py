"""Perfis LUX PERFORMANCE e LUX GLASS. Aplica via xfconf (propriedades reais do xfwm4)."""
import shutil, subprocess

PROFILES = {
    "performance": {
        "/general/use_compositing": ("bool", False),
        "/general/show_dock_shadow": ("bool", False),
        "/general/show_frame_shadow": ("bool", False),
        "/general/show_popup_shadow": ("bool", False),
    },
    "glass": {
        "/general/use_compositing": ("bool", True),
        "/general/show_dock_shadow": ("bool", True),
        "/general/show_frame_shadow": ("bool", True),
        "/general/show_popup_shadow": ("bool", True),
        "/general/frame_opacity": ("int", 90),
    },
}

def commands(profile):
    if profile not in PROFILES:
        raise ValueError(f"perfil desconhecido: {profile!r}")
    cmds = []
    for prop, (typ, val) in PROFILES[profile].items():
        v = str(val).lower() if typ == "bool" else str(val)
        cmds.append(["xfconf-query", "-c", "xfwm4", "-p", prop, "--create", "-t", typ, "-s", v])
    return cmds

def apply(profile, dry_run=False):
    cmds = commands(profile)
    if dry_run:
        return cmds
    if not shutil.which("xfconf-query"):
        raise RuntimeError("xfconf-query não encontrado (pacote xfconf)")
    for c in cmds:
        subprocess.run(c, check=True)
    return cmds
