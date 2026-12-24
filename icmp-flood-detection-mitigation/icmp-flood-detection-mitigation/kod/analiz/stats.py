"""
stats.py — Tekrarlar uzerinden ozet istatistik ve test.

Analiz birimi BAGIMSIZ KOSUDUR (her tekrar bir gozlem). Dondurulenler:
ortalama, standart sapma, medyan, %95 guven araligi (t tabanli).
Eslestirilmis tasarim (ayni kosular uzerinde dort yontem) icin Friedman testi
ve etki buyuklugu olarak Kendall's W.
"""
import math
import statistics as st

try:
    from scipy import stats as _sp
except Exception:
    _sp = None


def summary(values):
    xs = [v for v in values if v is not None]
    n = len(xs)
    if n == 0:
        return {"n": 0, "mean": None, "sd": None, "median": None, "ci95": (None, None)}
    mean = st.mean(xs)
    sd = st.stdev(xs) if n > 1 else 0.0
    med = st.median(xs)
    if n > 1:
        # t tabanli %95 GA
        tval = _sp.t.ppf(0.975, n - 1) if _sp else 1.96
        half = tval * sd / math.sqrt(n)
    else:
        half = 0.0
    return {"n": n, "mean": mean, "sd": sd, "median": med,
            "ci95": (mean - half, mean + half)}


def friedman(by_method):
    """by_method: {yontem: [tekrar basina deger]}. Esit uzunlukta olmali.
    Dondurur: (statistic, pvalue, kendalls_w) veya None (scipy yoksa / yetersiz)."""
    methods = list(by_method)
    cols = [by_method[m] for m in methods]
    n = len(cols[0])
    k = len(cols)
    if _sp is None or n < 2 or k < 3:
        return None
    if any(len(c) != n for c in cols):
        return None
    stat, p = _sp.friedmanchisquare(*cols)
    w = stat / (n * (k - 1)) if n * (k - 1) else 0.0   # Kendall's W
    return {"statistic": stat, "pvalue": p, "kendall_w": w, "n": n, "k": k}
