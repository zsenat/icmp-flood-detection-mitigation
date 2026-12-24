"""
defense_eval.py — Savunma degerlendirme olcumleri.

Her kosu icin:
- Mesru istemci erisilebilirligi: ping logundan paket kaybi (%) ve RTT (ort).
- iptables sayaclari: ACCEPT, DROP ve dusurme orani (%).
- CPU: mpstat'tan ortalama ve tepe kullanim.
Bu olcumler savunma kosullari (none/global/hashlimit) arasinda karsilastirilir.
"""
import re


def parse_ping(path):
    """ping ciktisindan kayip% ve rtt ort (ms). Yoksa None."""
    loss, rtt = None, None
    try:
        txt = open(path, errors="ignore").read()
    except FileNotFoundError:
        return {"loss_pct": None, "rtt_avg": None}
    m = re.search(r"(\d+(?:\.\d+)?)% packet loss", txt)
    if m:
        loss = float(m.group(1))
    m = re.search(r"min/avg/max\S* = [\d.]+/([\d.]+)/", txt)
    if m:
        rtt = float(m.group(1))
    return {"loss_pct": loss, "rtt_avg": rtt}


def _num(tok):
    """iptables sayaci: '1749K' -> 1749000 gibi sonekleri cozer."""
    tok = tok.strip()
    mult = {"K": 1e3, "M": 1e6, "G": 1e9}
    if tok and tok[-1] in mult:
        try:
            return int(float(tok[:-1]) * mult[tok[-1]])
        except ValueError:
            return None
    try:
        return int(tok)
    except ValueError:
        return None


def parse_iptables(path):
    """iptables -L -v -n [-x] ciktisindan ACCEPT/DROP paket sayaclari ve dusurme orani.
    Hem -v -n hem --line-numbers bicimini, hem de K/M sonekli sayilari destekler.
    Sutun duzeni: [num?] pkts bytes target ... ; pkts = target'tan iki onceki alan."""
    acc = drop = 0
    try:
        for line in open(path, errors="ignore"):
            if "icmp" not in line:
                continue
            p = line.split()
            tgt = None
            for i, tok in enumerate(p):
                if tok in ("ACCEPT", "DROP") and i >= 2:
                    tgt = (i, tok)
                    break
            if not tgt:
                continue
            i, name = tgt
            pkts = _num(p[i - 2])          # target'tan iki onceki alan = pkts
            if pkts is None:
                continue
            if name == "ACCEPT":
                acc += pkts
            else:
                drop += pkts
    except FileNotFoundError:
        return {"accept": None, "drop": None, "drop_rate": None}
    total = acc + drop
    rate = round(100.0 * drop / total, 4) if total else None
    return {"accept": acc, "drop": drop, "drop_rate": rate}


def cpu_stats(cpu_rows):
    """Pencere satirlarindaki cpu_usage degerlerinden ort/tepe."""
    vals = [r["cpu_usage"] for r in cpu_rows if isinstance(r["cpu_usage"], (int, float))]
    if not vals:
        return {"cpu_mean": None, "cpu_peak": None}
    return {"cpu_mean": round(sum(vals) / len(vals), 2), "cpu_peak": max(vals)}
