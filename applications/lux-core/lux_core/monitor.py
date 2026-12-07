"""Núcleo do LUX Monitor: RAM, CPU, disco, temperatura e processos (Linux /proc, /sys).
`proc` e `sys` são parametrizáveis para testes com árvores falsas."""
import os, time

def _read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()

def mem_info(proc="/proc"):
    kv = {}
    for line in _read(f"{proc}/meminfo").splitlines():
        k, _, v = line.partition(":")
        parts = v.split()
        if parts:
            kv[k] = int(parts[0])                      # kB
    total = kv["MemTotal"]
    avail = kv.get("MemAvailable", kv.get("MemFree", 0) + kv.get("Cached", 0))
    used = total - avail
    swap_t, swap_f = kv.get("SwapTotal", 0), kv.get("SwapFree", 0)
    return {"total_kb": total, "available_kb": avail, "used_kb": used,
            "percent": round(100.0 * used / total, 1) if total else 0.0,
            "swap_total_kb": swap_t, "swap_used_kb": swap_t - swap_f}

def _cpu_times(proc):
    first = _read(f"{proc}/stat").splitlines()[0].split()
    vals = [int(x) for x in first[1:9]]                # user nice system idle iowait irq softirq steal
    idle = vals[3] + vals[4]
    return sum(vals), idle

class CpuSampler:
    """percent() devolve o uso médio desde a chamada anterior (a 1ª chamada devolve 0.0)."""
    def __init__(self, proc="/proc"):
        self.proc = proc
        self._last = _cpu_times(proc)
    def percent(self):
        total, idle = _cpu_times(self.proc)
        lt, li = self._last
        self._last = (total, idle)
        dt, di = total - lt, idle - li
        return round(100.0 * (dt - di) / dt, 1) if dt > 0 else 0.0

def load_avg(proc="/proc"):
    return tuple(float(x) for x in _read(f"{proc}/loadavg").split()[:3])

def disk_usage(path="/"):
    st = os.statvfs(path)
    total, free = st.f_blocks * st.f_frsize, st.f_bavail * st.f_frsize
    used = total - st.f_bfree * st.f_frsize
    return {"path": path, "total": total, "used": used, "free": free,
            "percent": round(100.0 * used / (used + free), 1) if (used + free) else 0.0}

def temperatures(sys="/sys"):
    """[] quando o hardware/VM não expõe sensores (comum em máquinas virtuais)."""
    out = []
    base = f"{sys}/class/thermal"
    try:
        zones = sorted(d for d in os.listdir(base) if d.startswith("thermal_zone"))
    except OSError:
        return out
    for z in zones:
        try:
            out.append({"zone": z, "type": _read(f"{base}/{z}/type").strip(),
                        "celsius": int(_read(f"{base}/{z}/temp").strip()) / 1000.0})
        except (OSError, ValueError):
            continue
    return out

def _proc_stat(proc, pid):
    raw = _read(f"{proc}/{pid}/stat")
    l, r = raw.index("("), raw.rindex(")")             # o nome pode conter espaços/parênteses
    name = raw[l + 1:r]
    f = raw[r + 2:].split()
    return name, int(f[11]) + int(f[12])               # utime + stime (ticks)

class ProcessSampler:
    """snapshot() lista processos; cpu% é calculado entre snapshots consecutivos."""
    def __init__(self, proc="/proc", page_kb=None, clk_tck=None):
        self.proc = proc
        self.page_kb = page_kb or os.sysconf("SC_PAGE_SIZE") // 1024
        self.clk = clk_tck or os.sysconf("SC_CLK_TCK")
        self._prev, self._t = {}, None
    def snapshot(self, sort="mem", limit=15):
        now, ticks, rows = time.monotonic(), {}, []
        for pid in (d for d in os.listdir(self.proc) if d.isdigit()):
            try:
                name, t = _proc_stat(self.proc, pid)
                rss_pages = int(_read(f"{self.proc}/{pid}/statm").split()[1])
            except (OSError, ValueError, IndexError):
                continue                               # processo terminou durante a leitura
            ticks[pid] = t
            cpu = 0.0
            if self._t is not None and pid in self._prev and now > self._t:
                cpu = 100.0 * (t - self._prev[pid]) / self.clk / (now - self._t)
            rows.append({"pid": int(pid), "name": name, "rss_kb": rss_pages * self.page_kb,
                         "cpu_percent": round(max(cpu, 0.0), 1)})
        self._prev, self._t = ticks, now
        key = "cpu_percent" if sort == "cpu" else "rss_kb"
        return sorted(rows, key=lambda r: r[key], reverse=True)[:limit]

def snapshot_all():
    """Resumo único para uso na CLI/UI."""
    return {"mem": mem_info(), "load": load_avg(), "disk": disk_usage("/"), "temps": temperatures()}
