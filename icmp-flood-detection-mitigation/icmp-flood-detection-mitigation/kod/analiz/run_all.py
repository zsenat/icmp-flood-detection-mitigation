"""
run_all.py — Tum analiz hatti.

Girdi klasoru (orchestrator ciktisi): phases.csv, runs.csv, pcap/, veriler/, loglar/
Uretir (out/ altinda):
  windows/<id>.csv         her kosu icin 1sn pencere tablosu (etiketli)
  detection_per_run.csv    her (kosu,yontem) icin metrikler
  detection_summary.csv    yontem basina tekrarlar uzerinden ort/SS/medyan/%95 GA + Friedman
  defense_per_run.csv      her kosu icin mesru kayip/RTT, CPU, drop orani
  defense_summary.csv      kosul (none/global/hashlimit) basina ozet
  figures/*.png

Kullanim:  python3 -I run_all.py <girdi_klasoru> [cikti_klasoru]
"""
import os, sys, csv, glob
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import windows as W
import detectors as D
import metrics as M
import defense_eval as DE
import stats as S


def load_runs(root):
    runs = []
    rp = os.path.join(root, "runs.csv")
    if not os.path.exists(rp):
        return runs
    with open(rp, newline="") as f:
        for row in csv.DictReader(f):
            runs.append(row)
    return runs


def main(root, out=None):
    out = out or os.path.join(root, "out")
    os.makedirs(os.path.join(out, "windows"), exist_ok=True)
    os.makedirs(os.path.join(out, "figures"), exist_ok=True)
    # Temiz manifesti tercih et (tekrarlanan/iptal faz kayitlari ayiklanmis);
    # yoksa ham phases.csv'ye don.
    phases_csv = os.path.join(root, "phases_temiz.csv")
    if not os.path.exists(phases_csv):
        phases_csv = os.path.join(root, "phases.csv")
    runs = load_runs(root)
    if not runs:
        print("runs.csv bulunamadi veya bos:", root); return

    det_rows = []          # per (run, method) metrikleri
    def_rows = []          # per run savunma olcumleri
    f1_by_method = {m: {} for m in D.DETECTORS}   # method -> {cond: [f1,...]} (none kosulunda da tespit olur)
    example_done = set()

    for r in runs:
        rid, cond = r["experiment_id"], r["condition"]
        pcap = os.path.join(root, r["capture"])
        cpu = os.path.join(root, r["cpu"])
        if not os.path.exists(pcap):
            print("  atlanıyor (pcap yok):", pcap); continue
        phases = W.load_phases(phases_csv, rid)
        rows = W.build_windows(pcap, phases, cpu)
        if not rows:
            continue
        W.write_windows_csv(rows, os.path.join(out, "windows", rid + ".csv"))

        # --- tespit (yalnizca saldiri iceren kosullar anlamli; hepsinde calistiriyoruz) ---
        signal = [x["packets_per_second"] for x in rows]
        labels = [x["label"] for x in rows]
        baseline_n = sum(1 for x in rows if x["rel"] < 12)  # ilk ~12 pencere baseline warm-up
        baseline_n = max(5, baseline_n)
        for mname, fn in D.DETECTORS.items():
            alarms = fn(signal, baseline_n)
            mt = M.metrics(labels, alarms)
            delay, _ = M.detection_delay(rows, alarms)
            mt.update({"experiment_id": rid, "condition": cond, "method": mname,
                       "detection_delay_s": round(delay, 2)})
            det_rows.append(mt)
            f1_by_method[mname].setdefault(cond, []).append(mt["f1"])

        # --- savunma olcumleri ---
        ping = DE.parse_ping(os.path.join(root, r["legit_ping"]))
        ipt = DE.parse_iptables(os.path.join(root, r["iptables_after"]))
        cpu_s = DE.cpu_stats(rows)
        def_rows.append({"experiment_id": rid, "condition": cond,
                         "legit_loss_pct": ping["loss_pct"], "legit_rtt_avg": ping["rtt_avg"],
                         "drop_rate": ipt["drop_rate"], "accept": ipt["accept"], "drop": ipt["drop"],
                         "cpu_mean": cpu_s["cpu_mean"], "cpu_peak": cpu_s["cpu_peak"]})

        # --- ornek zaman serisi figuru (ilk 'none' kosusu) ---
        if cond not in example_done and cond == "none":
            example_done.add(cond)
            xs = [x["rel"] for x in rows]
            plt.figure(figsize=(7, 3.4))
            plt.plot(xs, [x["icmp_request_count"] for x in rows], label="echo-request", color="#c0392b", lw=1.2)
            plt.plot(xs, [x["icmp_reply_count"] for x in rows], label="echo-reply", color="#1f6feb", lw=1.4)
            plt.xlabel("Zaman (sn)"); plt.ylabel("Paket / sn")
            plt.title(f"Zaman serisi ({rid}): istek ve yanit")
            plt.legend(fontsize=8, frameon=False); plt.grid(alpha=.25); plt.tight_layout()
            plt.savefig(os.path.join(out, "figures", "ornek_zaman_serisi.png"), dpi=150); plt.close()

    # ---------------- yaz: per-run tespit ----------------
    _write_csv(os.path.join(out, "detection_per_run.csv"), det_rows,
               ["experiment_id", "condition", "method", "accuracy", "precision",
                "recall", "f1", "fpr", "fnr", "detection_delay_s", "TP", "FP", "FN", "TN"])

    # ---------------- ozet: yontem basina (saldiri iceren kosullar; none dahil) ----------------
    # Yontem karsilastirmasi icin saldiri iceren kosullari birlestir (global+hashlimit+none hepsinde
    # ayni saldiri uygulanir; etiketler manifestten gelir). F1 tekrarlar uzerinden ozetlenir.
    methods = list(D.DETECTORS)
    all_f1 = {m: [v for cond in f1_by_method[m] for v in f1_by_method[m][cond]] for m in methods}
    summ_rows = []
    for m in methods:
        s = S.summary(all_f1[m])
        summ_rows.append({"method": m, "params": D.PARAMS[m], "metric": "F1",
                          "n": s["n"], "mean": _r(s["mean"]), "sd": _r(s["sd"]),
                          "median": _r(s["median"]), "ci95_low": _r(s["ci95"][0]),
                          "ci95_high": _r(s["ci95"][1])})
    _write_csv(os.path.join(out, "detection_summary.csv"), summ_rows,
               ["method", "params", "metric", "n", "mean", "sd", "median", "ci95_low", "ci95_high"])

    # Friedman (yontemler, tekrar basina F1) — tum yontemlerde ayni tekrar sayisi gerekir
    nmin = min(len(all_f1[m]) for m in methods) if methods else 0
    fr = None
    if nmin >= 2:
        fr = S.friedman({m: all_f1[m][:nmin] for m in methods})
    with open(os.path.join(out, "friedman.txt"), "w") as f:
        f.write("Friedman testi (yontemler arasi F1, eslestirilmis tekrarlar)\n")
        f.write(str(fr) + "\n")

    # ---------------- yaz: savunma ----------------
    _write_csv(os.path.join(out, "defense_per_run.csv"), def_rows,
               ["experiment_id", "condition", "legit_loss_pct", "legit_rtt_avg",
                "drop_rate", "accept", "drop", "cpu_mean", "cpu_peak"])
    conds = []
    for d in def_rows:
        if d["condition"] not in conds:
            conds.append(d["condition"])
    dsum = []
    for c in conds:
        sub = [d for d in def_rows if d["condition"] == c]
        for metric in ["legit_loss_pct", "legit_rtt_avg", "drop_rate", "cpu_mean", "cpu_peak"]:
            s = S.summary([d[metric] for d in sub])
            dsum.append({"condition": c, "metric": metric, "n": s["n"],
                         "mean": _r(s["mean"]), "sd": _r(s["sd"]), "median": _r(s["median"]),
                         "ci95_low": _r(s["ci95"][0]), "ci95_high": _r(s["ci95"][1])})
    _write_csv(os.path.join(out, "defense_summary.csv"), dsum,
               ["condition", "metric", "n", "mean", "sd", "median", "ci95_low", "ci95_high"])

    _figures(out, methods, all_f1, def_rows, conds)
    print("Bitti. Cikti:", out)
    if fr:
        print("Friedman:", fr)


def _r(x, nd=4):
    return round(x, nd) if isinstance(x, (int, float)) else x


def _write_csv(path, rows, cols):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def _mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return sum(xs) / len(xs) if xs else 0.0


def _figures(out, methods, all_f1, def_rows, conds):
    fig_dir = os.path.join(out, "figures")
    # 1) Tespit: yontem basina ortalama F1
    plt.figure(figsize=(6, 3.4))
    means = [_mean(all_f1[m]) for m in methods]
    plt.bar(methods, means, color="#1f6feb")
    for i, v in enumerate(means):
        plt.text(i, v + .01, f"{v:.2f}", ha="center", fontsize=9)
    plt.ylim(0, 1.05); plt.ylabel("Ortalama F1"); plt.title("Tespit yontemleri: F1")
    plt.grid(axis="y", alpha=.25); plt.tight_layout()
    plt.savefig(os.path.join(fig_dir, "tespit_f1.png"), dpi=150); plt.close()

    # 2) Savunma: kosul basina mesru kayip ve drop orani
    def by_cond(metric):
        return [_mean([d[metric] for d in def_rows if d["condition"] == c]) for c in conds]
    if conds:
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
        ax[0].bar(conds, by_cond("legit_loss_pct"), color="#e67e22")
        ax[0].set_title("Mesru istemci paket kaybi (%)"); ax[0].set_ylabel("%")
        ax[0].grid(axis="y", alpha=.25)
        ax[1].bar(conds, by_cond("drop_rate"), color="#16a085")
        ax[1].set_title("Saldiri dusurme orani (%)"); ax[1].set_ylabel("%")
        ax[1].grid(axis="y", alpha=.25)
        plt.tight_layout()
        plt.savefig(os.path.join(fig_dir, "savunma_karsilastirma.png"), dpi=150); plt.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
