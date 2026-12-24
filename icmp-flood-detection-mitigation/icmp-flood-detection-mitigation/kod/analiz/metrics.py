"""
metrics.py — Siniflandirma metrikleri ve tespit gecikmesi.

Pencere bazli: her pencere icin gercek etiket (label) ve alarm (0/1).
Hesaplar: confusion (TP/FP/FN/TN), Accuracy, Precision, Recall, F1, FPR, FNR.
Tespit gecikmesi: her saldiri bloku icin ilk saldiri penceresinden ilk alarma
kadar gecen pencere (saniye) sayisi; bloklar uzerinden ortalanir.
"""


def confusion(labels, alarms):
    tp = fp = fn = tn = 0
    for y, a in zip(labels, alarms):
        if y == 1 and a == 1: tp += 1
        elif y == 0 and a == 1: fp += 1
        elif y == 1 and a == 0: fn += 1
        else: tn += 1
    return tp, fp, fn, tn


def _safe(n, d):
    return n / d if d else 0.0


def metrics(labels, alarms):
    tp, fp, fn, tn = confusion(labels, alarms)
    acc = _safe(tp + tn, tp + fp + fn + tn)
    prec = _safe(tp, tp + fp)
    rec = _safe(tp, tp + fn)          # = TPR
    f1 = _safe(2 * prec * rec, prec + rec)
    fpr = _safe(fp, fp + tn)
    fnr = _safe(fn, fn + tp)
    return {"TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "accuracy": acc, "precision": prec, "recall": rec,
            "f1": f1, "fpr": fpr, "fnr": fnr}


def detection_delay(rows, alarms):
    """Her saldiri bloku (ardisik label==1 dizisi) icin ilk alarma kadar gecen
    pencere sayisi. Blokta hic alarm yoksa blok uzunlugu (ceza) sayilir.
    Dondurur: ortalama gecikme (saniye) ve blok basina liste."""
    delays = []
    i, n = 0, len(rows)
    while i < n:
        if rows[i]["label"] == 1:
            j = i
            while j < n and rows[j]["label"] == 1:
                j += 1
            # blok [i, j)
            d = None
            for k in range(i, j):
                if alarms[k] == 1:
                    d = k - i
                    break
            delays.append(d if d is not None else (j - i))
            i = j
        else:
            i += 1
    avg = sum(delays) / len(delays) if delays else 0.0
    return avg, delays
