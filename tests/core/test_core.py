import os, sys, tempfile, unittest, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "applications", "lux-core"))
from lux_core import settings, apps, profiles, packages

DESKTOP = """[Desktop Entry]
Type=Application
Name={name}
Comment={comment}
Exec={exec}
Icon=x
Categories={cats}
{extra}
"""

class SettingsTest(unittest.TestCase):
    def test_defaults_and_persist(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "lux", "s.json")
            s = settings.load(p); self.assertEqual(s["profile"], "glass")
            s["dock"]["icon_size"] = 64; settings.save(s, p)
            self.assertEqual(settings.load(p)["dock"]["icon_size"], 64)
            self.assertIn("autohide", settings.load(p)["dock"])  # merge mantém chaves novas
    def test_corrupt_file_recovers(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.json"); open(p, "w").write("{quebrado")
            self.assertEqual(settings.load(p)["theme"], "light")
            self.assertTrue(os.path.exists(p + ".corrupt"))

class AppsTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        def mk(fn, **kw):
            kw.setdefault("extra", ""); kw.setdefault("comment", "")
            open(os.path.join(self.d.name, fn), "w").write(DESKTOP.format(**kw))
        mk("a.desktop", name="Firefox", exec="firefox %u", cats="Network;WebBrowser;")
        mk("b.desktop", name="Terminal", exec="xterm", cats="System;TerminalEmulator;", comment="shell")
        mk("c.desktop", name="Oculto", exec="x", cats="Utility;", extra="NoDisplay=true")
        mk("d.desktop", name="Fire Editor", exec="ed", cats="Development;")
    def tearDown(self): self.d.cleanup()
    def test_list_filters_hidden(self):
        names = [a["name"] for a in apps.list_apps([self.d.name])]
        self.assertEqual(names, ["Fire Editor", "Firefox", "Terminal"])
    def test_search_ranking(self):
        r = apps.search(apps.list_apps([self.d.name]), "fire")
        self.assertEqual([a["name"] for a in r], ["Fire Editor", "Firefox"])
        self.assertEqual(apps.search(apps.list_apps([self.d.name]), "shell")[0]["name"], "Terminal")
    def test_groups(self):
        g = apps.by_group(apps.list_apps([self.d.name]))
        self.assertEqual(set(g), {"Internet", "Sistema", "Desenvolvimento"})
    def test_exec_strips_field_codes(self):
        a = apps.list_apps([self.d.name])[1]
        self.assertEqual(apps.exec_argv(a), ["firefox"])
    def test_user_dir_overrides(self):
        with tempfile.TemporaryDirectory() as d2:
            open(os.path.join(d2, "a.desktop"), "w").write(DESKTOP.format(name="Custom", exec="c", cats="Network;", extra="", comment=""))
            r = apps.list_apps([d2, self.d.name])
            self.assertIn("Custom", [a["name"] for a in r]); self.assertNotIn("Firefox", [a["name"] for a in r])

class ProfilesTest(unittest.TestCase):
    def test_commands(self):
        c = profiles.apply("performance", dry_run=True)
        self.assertIn(["xfconf-query","-c","xfwm4","-p","/general/use_compositing","--create","-t","bool","-s","false"], c)
        with self.assertRaises(ValueError): profiles.commands("xyz")

class PackagesTest(unittest.TestCase):
    def test_apt_parse(self):
        class R: stdout = "htop - visualizador de processos\nvim - editor\n"
        r = packages.Apt().search("x", runner=lambda a: R)
        self.assertEqual(r[0], {"backend":"apt","id":"htop","description":"visualizador de processos"})
    def test_flatpak_parse(self):
        class R: stdout = "org.gimp.GIMP\tGIMP\tEditor de imagens\n"
        r = packages.Flatpak().search("gimp", runner=lambda a: R)
        self.assertEqual(r[0]["id"], "org.gimp.GIMP")
    def test_cmds_are_argv_lists(self):  # sem shell injection
        self.assertEqual(packages.Apt().install_cmd("a; rm -rf /")[-1], "a; rm -rf /")

if __name__ == "__main__": unittest.main()
