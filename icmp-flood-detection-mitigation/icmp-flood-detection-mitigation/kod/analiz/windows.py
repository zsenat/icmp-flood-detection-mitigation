"""
windows.py — PCAP + manifest -> 1 saniyelik pencere tablosu.

Her yakalama (bir kosu) icin saniye basina ICMP istek/yanit sayilari, bayt,
ve etiket uretir. ETIKETLER tespit algoritmasindan DEGIL, phases.csv'deki
bagimsiz deney zaman damgalarindan uretilir (geri bildirim gereksinimi).
Bos pencereler korunur.
"""
import csv, math
import dpkt


def _pcap_reader(f):
    try:
        f.seek(0); return dpkt.pcapng.Reader(f)
    except Exception:
        f.seek(0); return dpkt.pcap.Reader(f)


def read_icmp_per_second(pcap_path):
    """Pencere (epoch saniye) -> {'req','rep','bytes'} sayac sozlugu."""
    win = {}
    with open(pcap_path, "rb") as f:
        r = _pcap_reader(f)
        for ts, buf in r:
            s = int(math.floor(ts))
            w = win.setdefault(s, {"req": 0, "rep": 0, "bytes": 0})
            w["bytes"] += len(buf)
            try:
                ip = dpkt.ethernet.Ethernet(buf).data
                icmp = ip.data
                if isinstance(icmp, dpkt.icmp.ICMP):
                    if icmp.type == 8:
                        w["req"] += 1
                    elif icmp.type == 0:
                        w["rep"] += 1
            except Exception:
                pass
    return win


def load_phases(phases_csv, experiment_id):
    """Bir kosunun etiketli faz araliklarini dondurur: [(t_start,t_end,label)]."""
    out = []
    with open(phases_csv, newline="") as f:
        for row in csv.DictReader(f):
            if row["experiment_id"] != experiment_id:
                continue
            out.append((float(row["t_start"]), float(row["t_end"]), int(row["label"])))
    return out


def label_for_second(sec, phases):
    """Pencere [sec, sec+1) bir saldiri faziyle kesisiyorsa 1, aksi halde 0."""
    a, b = sec, sec + 1
    for t0, t1, lab in phases:
        if lab == 1 and not (b <= t0 or a >= t1):
            return 1
    return 0


def parse_mpstat(cpu_path):
    """mpstat 1 N ciktisindan sirayla CPU kullanimi (100-%idle) listesi."""
    cpu = []
    try:
        with open(cpu_path, errors="ignore") as f:
            for line in f:
                p = line.split()
                # 'all' satiri: son sutun %idle
                if len(p) >= 4 and p[2] == "all" and p[-1].replace(".", "", 1).isdigit():
                    if p[0] == "Average:":
                        continue
                    try:
                        cpu.append(round(100.0 - float(p[-1]), 2))
                    except ValueError:
                        pass
    except FileNotFoundError:
        pass
    return cpu


def build_windows(pcap_path, phases, cpu_path=None):
    """Bos pencereler dahil, sirali pencere satirlari dondurur.

    Her satir: rel (0'dan baslayan saniye), epoch, icmp_request_count,
    icmp_reply_count, packets_per_second, bytes_per_second, label, cpu_usage.
    """
    win = read_icmp_per_second(pcap_path)
    if not win:
        return []
    s0, s1 = min(win), max(win)
    cpu = parse_mpstat(cpu_path) if cpu_path else []
    rows = []
    for i, sec in enumerate(range(s0, s1 + 1)):
        w = win.get(sec, {"req": 0, "rep": 0, "bytes": 0})
        pps = w["req"] + w["rep"]
        rows.append({
            "rel": i,
            "epoch": sec,
            "icmp_request_count": w["req"],
            "icmp_reply_count": w["rep"],
            "packets_per_second": pps,
            "bytes_per_second": w["bytes"],
            "label": label_for_second(sec, phases),
            "cpu_usage": cpu[i] if i < len(cpu) else "",
        })
    return rows


def write_windows_csv(rows, out_path):
    cols = ["rel", "epoch", "icmp_request_count", "icmp_reply_count",
            "packets_per_second", "bytes_per_second", "label", "cpu_usage"]
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
