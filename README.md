# ICMP Flood Saldırılarının Eşik Tabanlı Tespiti ve iptables ile Azaltılması

İzole bir sanal ağ ortamında ICMP Flood (ping seli) saldırısının ağ trafiği üzerindeki
etkisini ölçen, dört farklı eşik tabanlı yöntemle **tespitini** karşılaştıran ve
`iptables` hız sınırlama ile **azaltılmasını** değerlendiren deneysel bir çalışma.

Bu depo, bir ağ/haberleşme dersi için hazırlanan IEEE formatındaki bilimsel bildirinin
tam sürümünü; deney kodunu, ham ölçümleri, analiz betiklerini ve yeniden üretilebilir
sonuçları içerir.

> **Kısa özet (TR):** Savunmasız saldırı kaydının %98,1'i ICMP paketidir ve trafik
> normal duruma göre yaklaşık üç büyüklük mertebesi yoğunlaşır. 15 bağımsız tekrar
> üzerinde karşılaştırılan yöntemler arasında **sabit 50 paket/saniye eşiği** en yüksek
> başarımı verir (F1 = 0,985, yanlış pozitif oranı 0). Kontrollü bir global-limit
> kaydında `iptables` kuralı gelen isteklerin **%99,24'ünü** yanıt üretmeden düşürür.

---

## İçindekiler
- [Özet](#özet)
- [Depo yapısı](#depo-yapısı)
- [Deney ortamı](#deney-ortamı)
- [Veri seti](#veri-seti)
- [Yöntem](#yöntem)
- [Nasıl çalıştırılır](#nasıl-çalıştırılır)
- [Bulgular](#bulgular)
- [Sınırlılıklar](#sınırlılıklar)
- [Makale](#makale)
- [Lisans ve iletişim](#lisans-ve-iletişim)

---

## Özet

ICMP Flood, saldırganın hedefe kısa sürede çok sayıda ICMP Echo Request göndererek
hedefin işlemci ve bant genişliği kaynaklarını tüketmeyi amaçladığı bir hizmet reddi
(DoS) saldırısıdır. Bu çalışma soruyu iki yönden ele alır: (1) saldırının trafikte
bıraktığı iz **hangi yöntemle güvenilir biçimde yakalanır**, (2) basit bir uç-nokta
savunması bu yükü **ne ölçüde azaltır**.

Tüm deneyler internete kapalı bir VMware laboratuvarında, üç Kali Linux sanal makinesiyle
yürütülmüştür. Anomali, saniye başına paket sayısı üzerinden ölçülmüş; sabit eşik ile
hareketli ortalama, Z-score ve EWMA gibi uyarlamalı yöntemler **aynı veri üzerinde ve
tekrarlı deneylerle** karşılaştırılmıştır. Savunmanın başarımı tahmine değil, `iptables`
paket sayaçlarına ve bağımsız paket kaydına dayandırılmıştır.

## Depo yapısı

```
icmp-flood-detection-mitigation/
├── makale/                     IEEE formatındaki bildiri (PDF + DOCX)
├── kod/
│   ├── analiz/                 Python analiz hattı (tespit + savunma + istatistik)
│   │   ├── run_all.py          Ana betik: tabloları ve grafikleri üretir
│   │   ├── windows.py          PCAP → 1 sn'lik pencere sinyali + etiketleme
│   │   ├── detectors.py        Sabit eşik, hareketli ortalama, Z-score, EWMA
│   │   ├── metrics.py          Accuracy/Precision/Recall/F1/FPR/FNR/gecikme
│   │   ├── defense_eval.py     Savunma koşullarında erişilebilirlik/CPU ölçümleri
│   │   └── stats.py            Friedman testi + Kendall's W
│   ├── lab/
│   │   ├── kurban_orchestrator.sh   Deneyi uçtan uca yürüten orchestrator
│   │   └── setup_ssh.md             Parolasız SSH/sudo kurulumu
│   ├── requirements.txt
│   └── manifest_schema.md      runs.csv / phases.csv alan sözlüğü
├── veri/                       Ham ölçümler (büyük PCAP'ler hariç — bkz. veri/pcap/)
│   ├── runs.csv                Her çalıştırmanın manifesti
│   ├── phases.csv              Ham faz zaman damgaları
│   ├── phases_temiz.csv        Temizlenmiş faz manifesti (15 × 7 = 105 faz)
│   ├── loglar/                 Meşru istemci ping çıktıları
│   ├── veriler/                CPU (mpstat) ve iptables sayaç çıktıları
│   └── orijinal_savunma_kaydi/ Kontrollü savunma kaydı (03_savunma.pcapng + iptables)
├── sonuclar/                   run_all.py'nin ürettiği tablolar, grafikler, pencere CSV'leri
│   ├── detection_summary.csv   Yöntem bazında F1 özeti (15 tekrar)
│   ├── detection_per_run.csv   Tekrar bazında tüm metrikler
│   ├── defense_summary.csv     Koşul bazında erişilebilirlik/CPU özeti
│   ├── friedman.txt            Friedman testi çıktısı
│   ├── figures/                Üretilen grafikler
│   └── windows/                Her tekrarın pencere sinyali (CSV)
├── sekiller/                   Bildiride kullanılan figürler
└── raporlar/                   Revizyon ve veri tutarlılık kontrol raporları
```

## Deney ortamı

- **Ana makine:** Intel Core i5-1340P işlemcili Windows bilgisayar, VMware.
- **Ağ:** Tüm bağdaştırıcılar **Host-only** (VMnet1, `192.168.17.0/24`) — internete kapalı,
  böylece saldırı trafiği gerçek bir ağa ulaşmaz.
- **Sanal makineler (Kali Linux, çekirdek 6.18.x, amd64):**
  - Saldırgan — `192.168.17.128`
  - Kurban — `192.168.17.129`
  - Meşru istemci — `192.168.17.130`
- **Araçlar:** trafik üretimi `hping3`, paket kaydı `tshark`/Wireshark, işlemci ölçümü
  `mpstat`, filtreleme `iptables`.

Topoloji ve deney akışı şemaları bildirinin Şekil 1 ve Şekil 2'sinde yer alır.

## Veri seti

Veri üç koşulda toplanmıştır: **savunmasız (none)**, **global hız sınırlama (iptables limit)**
ve **kaynak-başlı hız sınırlama (iptables hashlimit)**. Her koşul bir baseline alt-fazının
ardından yaklaşık 100, 1000 ve 10000 paket/saniye hedefli üç saldırı fazından oluşur ve
her koşul **5 kez** tekrarlanmıştır → toplam **15 bağımsız otomatik kayıt**.

Önemli noktalar:
- Her çalıştırmanın benzersiz bir kimliği vardır (`none_rep1` … `hashlimit_rep5`) ve
  ham veri, log ile raporlar bu kimlik üzerinden `runs.csv`'de birbirine bağlanır.
- Pencere etiketleri (saldırı/normal), tespit algoritmasının çıktısından **değil**,
  bağımsız faz zaman damgalarından üretilir; böylece döngüsel değerlendirmeden kaçınılır.
- `phases.csv` ham kayıttır (iptal edilen bir ilk koşunun tekrarlı satırlarını içerir);
  `phases_temiz.csv` ayıklanmış manifesttir (15 × 7 = 105 faz) ve analiz bunu kullanır.
- **Ham PCAP'ler (`veri/pcap/`, ~217 MB) boyutları nedeniyle depoya konmamıştır.**
  Nasıl edinileceği `veri/pcap/README.md` içinde açıklanmıştır. Savunmanın doğrulandığı
  kontrollü kayıt (`03_savunma.pcapng`) ise `veri/orijinal_savunma_kaydi/` altında yer alır.

Alan sözlüğü için `kod/manifest_schema.md` dosyasına bakınız.

## Yöntem

**Tespit** — saniye başına paket (pps) sinyali üzerinde dört eşik tabanlı yöntem,
koşunun saldırı öncesi baseline pencerelerinde kalibre edilir:
- **Sabit eşik:** 50 pps.
- **Hareketli ortalama:** pencere W = 10; eşik = önceki pencerelerin ortalaması + 3 × baseline standart sapması.
- **Z-score:** z = (x − son 10 pencere ortalaması) / standart sapma; z > 3 ise alarm (sıfır varyansta x > ortalama).
- **EWMA:** λ = 0,3; UCL = μ0 + 3·σ0·√(λ / (2 − λ)).

Her tekrar için karışıklık matrisi ile Accuracy, Precision, Recall, F1, yanlış pozitif
oranı (FPR), yanlış negatif oranı (FNR) ve tespit gecikmesi hesaplanır. Yöntemler arası
fark **Friedman testi**, etki büyüklüğü **Kendall's W** ile değerlendirilir.

**Savunma** — kurbanın güvenlik duvarında saniyede 10 echo isteği kabul edip (ani yük için
20'lik tolerans) kalanını düşüren bir `iptables` kuralı tanımlanır. Başarım, `iptables`
ACCEPT/DROP sayaçları ve paket kaydıyla doğrulanır.

## Nasıl çalıştırılır

### 1. Analizi yeniden üretme (ham PCAP gerektirmez)

`sonuclar/` klasöründeki tablolar ve pencere CSV'leri zaten depodadır. Analiz hattını
yeniden çalıştırmak için:

```bash
cd kod
python -m pip install -r requirements.txt
python analiz/run_all.py <veri_klasoru> --out <cikti_klasoru>
```

`run_all.py`, `runs.csv`'deki her çalıştırma için PCAP'i (varsa) pencereler, dört tespit
yöntemini uygular, savunma ölçümlerini toplar ve `sonuclar/` altındaki tabloları/grafikleri
üretir. **Ham PCAP'ler olmadan** pencere CSV'lerinden ileri analiz yapılabilir; sıfırdan
(PCAP → pencere) üretim için PCAP'leri `veri/pcap/` altına yerleştirin.

### 2. Deneyi sıfırdan tekrarlama (laboratuvar gerektirir)

Üç Kali VM kurup `kod/lab/setup_ssh.md`'deki parolasız SSH/sudo adımlarını uyguladıktan
sonra, kurban makinede:

```bash
bash kod/lab/kurban_orchestrator.sh
```

Orchestrator 3 koşul × 5 tekrar (N = 5) için saldırıyı SSH ile tetikler, trafiği `tshark`
ile kaydeder, CPU ve meşru istemci erişilebilirliğini ölçer ve `runs.csv` / `phases.csv`
manifestlerini üretir.

## Bulgular

- **Saldırının izi çok belirgindir:** savunmasız kayıtta 117.870 çerçevenin %98,1'i ICMP'dir;
  en yoğun aşamada saniyede ~9264 pakete ulaşılır. Baseline ~2 pps ile saldırı arasında
  yaklaşık üç büyüklük mertebesi fark vardır.
- **Sabit eşik en iyi sonucu verir** (15 tekrar ortalaması):
  - Sabit eşik (50 pps): F1 = **0,985**, FPR = 0, gecikme 0,35 sn
  - EWMA: F1 = 0,839 (ancak FPR ≈ 0,48)
  - Hareketli ortalama: F1 = 0,646
  - Z-score: F1 = 0,213
- **Fark istatistiksel olarak anlamlıdır:** Friedman χ²(3) = 45,0, p < 0,001; Kendall's
  W = 1,0 (15 tekrarın tamamında yöntem sıralaması aynı).
- **Savunma (kontrollü global-limit kaydı):** gelen 62.925 Echo Request isteğinin 62.449'u
  düşürülmüş, 476'sı kabul edilmiştir → **%99,24** düşürme; kurbanın yanıt hızı kuralın
  öngördüğü gibi ~10 paket/saniyede sabit kalmıştır.

## Sınırlılıklar

- Deney **tek saldırgan ve tek kurbanla**, internete kapalı bir sanal ağda yürütülmüştür;
  sonuçlar çok kaynaklı (dağıtık) DDoS'a doğrudan genellenemez.
- Mutlak paket hızları sanal ortamın donanımından etkilenir; ancak tüm senaryolar aynı
  ortamda çalıştığından senaryolar arası karşılaştırma geçerliliğini korur.
- **Otomatik** çok koşullu koşularda `iptables` ACCEPT/DROP sayaçları sıfırdır; yani bu
  turda hız sınırlama devreye girmemiştir. Bu nedenle otomatik `global`/`hashlimit`
  koşulları etkin bir savunma karşılaştırması olarak yorumlanmamalı, savunmanın
  doğrulanmış niceliksel sonucu ayrı kontrollü kayda (%99,24) dayandırılmalıdır. Global ile
  hashlimit'in nicel karşılaştırması gelecek çalışmaya bırakılmıştır.
- Bazı donanım/yazılım ayrıntıları belgelenmemiş ve tahmin edilmemiştir.

## Makale

Çalışmanın tam metni `makale/` klasöründedir (IEEE iki sütun formatı, PDF ve düzenlenebilir
DOCX). Veri tutarlılık kontrolü ve revizyon notları `raporlar/` altındadır.

## Lisans ve iletişim

- Lisans: MIT (bkz. `LICENSE`). Akademik kullanımda lütfen çalışmaya atıf veriniz.
- Hazırlayan: **Zeynep Sena Taşolar** — İstanbul Esenyurt Üniversitesi, Bilgisayar Mühendisliği
- GitHub: [@zsenat](https://github.com/zsenat)

> Not: Bu depo yalnızca eğitim ve araştırma amaçlıdır. Buradaki saldırı araçları ve
> teknikleri yalnızca sahibi olduğunuz veya açık izniniz bulunan izole sistemlerde
> kullanılmalıdır.
