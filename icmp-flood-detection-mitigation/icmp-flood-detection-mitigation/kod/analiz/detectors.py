"""
detectors.py — Dort esik tabanli tespit yontemi.

Giris: bir kosunun pencere sinyali (varsayilan: packets_per_second).
Her yontem, her pencere icin alarm (0/1) uretir. Yontemler, kosunun saldiri
oncesi BASELINE pencereleri uzerinde kalibre edilir (zaman bazli ayrim:
kalibrasyon ve test ayni kosunun farkli zaman dilimleridir, rastgele bolme yok).

Parametreler aciktir ve raporlanmalidir. Sifir varyans durumu her yontemde
ayrica ele alinir.
"""
import math


def _mean_std(xs):
    n = len(xs)
    if n == 0:
        return 0.0, 0.0
    m = sum(xs) / n
    if n == 1:
        return m, 0.0
    var = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(var)


def fixed_threshold(signal, T=50):
    """Sabit esik (referans yontem). pps > T ise alarm."""
    return [1 if x > T else 0 for x in signal]


def moving_average(signal, baseline_n, W=10, K=3, min_margin=10):
    """Hareketli ortalama. Esik = onceki W pencerenin ortalamasi + K*baseline_std.
    Baseline std 0 ise min_margin tabani kullanilir."""
    _, bstd = _mean_std(signal[:baseline_n])
    margin = max(K * bstd, min_margin)
    out = []
    for i, x in enumerate(signal):
        lo = max(0, i - W)
        prev = signal[lo:i]
        base = (sum(prev) / len(prev)) if prev else (sum(signal[:baseline_n]) / max(1, baseline_n))
        out.append(1 if x > base + margin else 0)
    return out


def zscore(signal, baseline_n, Z=3.0, W=10):
    """Z-score. z = (x - onceki W ort) / onceki W std; z > Z ise alarm.
    Sifir varyans (std=0): x, pencere ortalamasindan buyukse alarm."""
    out = []
    for i, x in enumerate(signal):
        lo = max(0, i - W)
        prev = signal[lo:i] if i > 0 else signal[:baseline_n]
        m, s = _mean_std(prev)
        if s == 0:
            out.append(1 if x > m else 0)       # sifir varyans kurali
        else:
            out.append(1 if (x - m) / s > Z else 0)
    return out


def ewma(signal, baseline_n, lam=0.3, L=3.0):
    """EWMA kontrol semasi. Baseline'dan mu0, sigma0 kestirilir;
    UCL = mu0 + L*sigma0*sqrt(lam/(2-lam)). EWMA istatistigi UCL'yi asarsa alarm.
    sigma0=0 ise UCL=mu0, yani baseline uzerindeki her artis alarm uretir."""
    mu0, sig0 = _mean_std(signal[:baseline_n])
    ucl = mu0 + L * sig0 * math.sqrt(lam / (2 - lam)) if sig0 > 0 else mu0
    out, z = [], mu0
    for x in signal:
        z = lam * x + (1 - lam) * z
        out.append(1 if z > ucl else 0)
    return out


DETECTORS = {
    "fixed": lambda sig, bn: fixed_threshold(sig, T=50),
    "movavg": lambda sig, bn: moving_average(sig, bn, W=10, K=3),
    "zscore": lambda sig, bn: zscore(sig, bn, Z=3.0, W=10),
    "ewma":   lambda sig, bn: ewma(sig, bn, lam=0.3, L=3.0),
}

PARAMS = {
    "fixed": "T=50 pps",
    "movavg": "W=10, K=3*baseline_std (taban 10 pps)",
    "zscore": "W=10, Z=3; std=0 -> x>ortalama",
    "ewma": "lambda=0.3, L=3; UCL=mu0+L*sigma0*sqrt(l/(2-l))",
}
