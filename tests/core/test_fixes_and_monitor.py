import os, sys, json, time, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "applications", "lux-core"))
from lux_core import settings, apps, monitor

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(text)

class SettingsValidationTest(unittest.TestCase):
    def test_set_value_ok_and_invalid(self):
        s = settings.load("/nonexistent/x.json")
        settings.set_value(s, "dock.icon_size", 64); self.assertEqual(s["dock"]["icon_size"], 64)
        for path, bad in [("dock.icon_size", 9999), ("dock.icon_size", True), ("dock.position", "topo"),
                          ("profile", "turbo"), ("animations.speed", 0)]:
            with self.assertRaises(ValueError, msg=f"{path}={bad}"): settings.set_value(s, path, bad)
        with self.assertRaises(KeyError): settings.set_value(s, "dock.inexistente", 1)
        self.assertEqual(s["dock"]["icon_size"], 64)       # inválido não altera
    def test_hand_edited_garbage_is_sanitized(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.json")
            w(p, json.dumps({"profile": "xyz", "dock": {"icon_size": "grande"}, "energy": 5}))
            s = settings.load(p)
            self.assertEqual((s["profile"], s["dock"]["icon_size"], s["energy"]["mode"]), ("glass", 48, "balanced"))

class AppsFixesTest(unittest.TestCase):
    def test_localized_name(self):
        with tempfile.TemporaryDirectory() as d:
            w(f"{d}/a.desktop", "[Desktop Entry]\nType=Application\nName=Files\nName[pt_BR]=Arquivos\nName[pt]=Ficheiros\nExec=thunar\n")
            self.assertEqual(apps.list_apps([d], lang="pt_BR.UTF-8")[0]["name"], "Arquivos")
            self.assertEqual(apps.list_apps([d], lang="pt_PT")[0]["name"], "Ficheiros")
            self.assertEqual(apps.list_apps([d], lang="C")[0]["name"], "Files")
    def test_malformed_exec_is_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            w(f"{d}/bad.desktop", '[Desktop Entry]\nType=Application\nName=Ruim\nExec=foo "aspas abertas\n')
            w(f"{d}/ok.desktop", "[Desktop Entry]\nType=Application\nName=Bom\nExec=true\n")
            self.assertEqual([a["name"] for a in apps.list_apps([d])], ["Bom"])
    def test_launch_real_process_is_reaped(self):
        app = {"id": "t", "exec": "true", "terminal": False}
        p = apps.launch(app); time.sleep(0.5)
        self.assertEqual(p.returncode, 0)                   # a thread já recolheu: sem zumbi

FAKE_STAT = "cpu  100 0 100 800 0 0 0 0 0 0\ncpu0 100 0 100 800 0 0 0 0 0 0\n"
class MonitorFakeTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = self.d.name
        w(f"{self.p}/meminfo", "MemTotal: 1000000 kB\nMemFree: 100000 kB\nMemAvailable: 600000 kB\nSwapTotal: 200 kB\nSwapFree: 50 kB\n")
        w(f"{self.p}/stat", FAKE_STAT)
        w(f"{self.p}/loadavg", "0.50 0.25 0.10 1/100 999\n")
        # processo cujo nome tem espaço e parênteses (caso difícil do /proc)
        w(f"{self.p}/42/stat", "42 (my (weird) app) S 1 1 1 0 -1 0 0 0 0 0 10 5 0 0 20 0 1 0 1 1 1\n")
        w(f"{self.p}/42/statm", "100 50 10 0 0 0 0\n")
        w(f"{self.p}/43/stat", "43 (big) S 1 1 1 0 -1 0 0 0 0 0 1 1 0 0 20 0 1 0 1 1 1\n")
        w(f"{self.p}/43/statm", "9999 4000 10 0 0 0 0\n")
        w(f"{self.p}/self_not_pid/x", "ignorado")
    def tearDown(self): self.d.cleanup()
    def test_mem(self):
        m = monitor.mem_info(self.p)
        self.assertEqual((m["used_kb"], m["percent"], m["swap_used_kb"]), (400000, 40.0, 150))
    def test_cpu_percent(self):
        c = monitor.CpuSampler(self.p)
        w(f"{self.p}/stat", "cpu  200 0 200 900 0 0 0 0 0 0\n")   # +200 ativos, +100 idle => 66.7%
        self.assertEqual(c.percent(), 66.7)
    def test_load(self): self.assertEqual(monitor.load_avg(self.p), (0.5, 0.25, 0.1))
    def test_processes(self):
        ps = monitor.ProcessSampler(self.p, page_kb=4, clk_tck=100)
        rows = ps.snapshot()
        self.assertEqual([r["name"] for r in rows], ["big", "my (weird) app"])
        self.assertEqual(rows[0]["rss_kb"], 16000)
    def test_process_vanishing_is_ignored(self):
        os.remove(f"{self.p}/43/statm")
        self.assertEqual([r["pid"] for r in monitor.ProcessSampler(self.p, 4, 100).snapshot()], [42])
    def test_temperatures(self):
        w(f"{self.p}/class/thermal/thermal_zone0/type", "x86_pkg_temp\n"); w(f"{self.p}/class/thermal/thermal_zone0/temp", "45500\n")
        self.assertEqual(monitor.temperatures(self.p), [{"zone": "thermal_zone0", "type": "x86_pkg_temp", "celsius": 45.5}])
        self.assertEqual(monitor.temperatures("/nao/existe"), [])   # VM sem sensores

@unittest.skipUnless(os.path.exists("/proc/meminfo"), "sem /proc")
class MonitorLiveSmokeTest(unittest.TestCase):
    def test_real_system(self):
        m = monitor.mem_info(); self.assertTrue(0 < m["used_kb"] < m["total_kb"])
        ps = monitor.ProcessSampler(); ps.snapshot(); time.sleep(0.2)
        rows = ps.snapshot(); self.assertTrue(len(rows) >= 1)
        self.assertTrue(0 <= monitor.disk_usage("/")["percent"] <= 100)

if __name__ == "__main__": unittest.main()
