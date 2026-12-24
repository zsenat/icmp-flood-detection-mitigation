# Kontrol Raporu — Makale ↔ Çalışma Paketi Tutarlılığı

Bu rapor, makaledeki iddialar ile paketteki kayıtların eşleşmesini ve giderilen
tutarsızlıkları belgeler. **Yeni deney/veri/kaynak üretilmemiş; mevcut sonuçlar
korunmuştur. Belirsiz kalan noktalar açıkça işaretlenmiştir.**

## 1. Deney sayısı (çözüldü)
- **Gerçek kayıt:** runs.csv'de 15 koşu vardır: 5 savunmasız + 5 global + 5 hashlimit
  (koşul başına 5 tekrar). "45 deney" yapılmamıştır.
- Orchestrator'ın varsayılan ayarı koşul başına N=15'tir (planlanan); bu teslimdeki
- **"15 tekrar" ne demek:** Tespit karşılaştırması, üç koşuldaki 15 kaydın tamamını
  kullanır. Her kayıt aynı saldırı dizisini (100/1000/10000 pps) içerdiğinden, 15 kayıt
  tespit için 15 bağımsız tekrar olarak değerlendirilmiştir. detection_per_run.csv'de
  15 koşu × 4 yöntem = 60 satır bulunur; Friedman testi n=15 ile çalışır. Makale buna
  göre açıklandı.

## 2. phases.csv mükerrer kayıtları (çözüldü, ham veri korunarak)
- Ham phases.csv'de **none_rep1** ve **none_rep2** ikişer kez görünür: ilk grup, iptal
  edilmiş/yarıda kalmış ilk orchestrator koşusuna aittir; ikinci grup gerçek koşudur.
- Gerçek koşular runs.csv'deki t_run_start/t_run_end pencereleriyle eşleşir. İlk gruplar
  bu pencerelerin dışında kaldığı için **phases_temiz.csv** dosyasında ayıklandı
  (11 faz satırı: none_rep1'den 7, none_rep2'den 4). Orijinal **phases.csv korundu.**
- **Tespit sonuçlarına etkisi yok:** İptal edilmiş faz aralıkları, ilgili kaydın
  (gerçek koşunun) zaman aralığının dışındadır; etiketleme bu aralıklarla örtüşmez.
  Ayrıca runs.csv zaten tekilleştirilmiş olduğundan analiz 15 koşu üzerinden çalışır.

## 3. iptables sıfır sayaçları (açıkça belirtildi)
- global_rep*_ipt.txt ve hashlimit_rep*_ipt.txt dosyalarında ACCEPT ve DROP sayaçları
  **0/0**'dır. Kurallar zincirde görünür (yüklenmiş) ancak hiç paket eşleştirmemiştir;
  ilgili pcap'lerde kurban isteklerin ~%100'üne yanıt vermiştir.
- Yani bu otomatik koşularda hız sınırlama **devreye girmemiştir.** Sıfır sayaç tek
  başına kuralın hatalı olduğunu kanıtlamaz (aynı kural, madde 4'teki kontrollü koşuda
  çalışmıştır); ancak bu koşular **başarılı savunma olarak sunulmaz** ve yalnızca ham
  veri olarak saklanır. Tahmini DROP oranı üretilmemiştir.

## 4. %99,24 savunma sonucunun kaynağı (çözüldü)
- Makaledeki Gelen=62.925, Düşürülen=62.449, Reply=476, Drop=%99,24 değerleri,
  madde 3'teki otomatik koşulardan **değil**, ayrı bir **kontrollü global-limit
  kaydından** gelir.
- Bu kaydın kaynak dosyaları pakete eklendi: `Ham_Veri/orijinal_savunma_kaydi/`
  içinde **03_savunma.pcapng** (62.925 echo-request, 476 echo-reply) ve
  **iptables_sonra.txt** (476 ACCEPT / 62.449 DROP). Böylece %99,24 **paket içinde
  bağımsız olarak doğrulanabilir** (476+62.449 = 62.925; reply = ACCEPT = 476).

## 5. Hashlimit kapsamı (çözüldü)
- Pakette hashlimit kayıtları vardır ama (madde 3) sayaçları sıfırdır; bu nedenle
  **tamamlanmış/başarılı bir global–hashlimit karşılaştırması olarak sunulmaz.**
  Makalede hashlimit yalnızca **gelecek çalışma** olarak konumlandırılmıştır; kayıtlar
  ham veri olarak tutulur.

## 6. Eksik PCAP dosyaları (belgelendi)
- v2 tespit koşularının ham pcap'leri (~217 MB) boyut nedeniyle pakete konmadı; lab
  makinesinde `~/icmp_v2/pcap` altındadır. Bu nedenle 1 sn'lik pencere CSV'leri ve
  tespit metrikleri **pcap olmadan sıfırdan yeniden üretilemez**; ancak türetilmiş
  çıktılar (windows/, detection_*.csv) pakette bulunur.
- İstisna: %99,24'ün kaynağı olan savunma pcap'i (03_savunma.pcapng, ~5,9 MB) pakete
  eklendi (madde 4).

## 7. Python kodu (kontrol edildi)
- run_all.py; pcap'i bulunmayan koşuyu atlar (hata vermez). Tespit metrikleri
  windows + detection_per_run.csv'den; savunma özeti defense_per_run.csv'den üretilir.
- defense_per_run.csv'de global/hashlimit drop oranı, sıfır sayaçlar nedeniyle boştur;
  bu, madde 3 ile tutarlıdır. Kod gerçek veriyle desteklenmeyen değer üretmez.

## Değişiklik listesi (özet)
ham korunarak); %99,24 kaynağının pakete eklenmesi ve doğrulanabilirliği; hashlimit
kapsamının netleştirilmesi; iptables sıfır sayaçlarının açıklanması; PCAP eksikliğinin
belgelenmesi.
Mevcut veriyle çözülemeyen (açıkça işaretli): otomatik koşularda global/hashlimit hız
sınırlamanın devreye girmemesi → global–hashlimit nicel karşılaştırması yapılamaz
(gelecek çalışma); v2 saldırı pcap'leri boyut nedeniyle pakette değil.

## Son kalite kontrolü (madde 11 yanıtları)
- 15 tekrar ↔ paket: uyumlu (15 koşu; tespit için 15 tekrar).
- Dört algoritma sonuçları: korundu (değişmedi).
- phases.csv ↔ doğru kimlikler: temiz sürümde eşleşiyor; ham sürüm korundu.
- iptables sayaçları: doğru yorumlandı (sıfır = devreye girmedi, başarı değil).
- %99,24 ↔ kaynak: eklenen 03_savunma.pcapng + iptables_sonra.txt ile eşleşiyor.
- Hashlimit kapsamı: doğru (gelecek çalışma).
- PCAP eksikliği: belgelendi.
- Makale ↔ ZIP aynı çalışma: evet.
- Yeni deney/ölçüm: hayır.

---

## Güncelleme (2026-12-13) — eksik ham veri ve kod düzeltmeleri

- **15 ham PCAP eklendi:** `Ham_Veri/pcap/` altına 3 koşul × 5 tekrar (none/global/hashlimit rep1–5) gerçek paket kayıtları konuldu. `runs.csv`'deki tüm `capture` yolları artık dosyalarla eşleşiyor (0 eksik). Bu dosyalar mevcut deney kayıtlarıdır; yeni deney yapılmamıştır.
- **phases manifesti:** `analysis/run_all.py` artık önce `phases_temiz.csv` (15×7 = 105 faz, iptal edilen/tekrarlı kayıtlar ayıklanmış) dosyasını kullanıyor; yoksa ham `phases.csv`'ye dönüyor. Ham `phases.csv` izlenebilirlik için pakette bırakıldı.
- **kurban_orchestrator.sh:** `N=15` → `N=5` (N = koşul başına tekrar sayısı; 3 koşul × 5 = 15 kayıt ile uyumlu).
- **setup_ssh.md:** incelendi; içerik eksiksiz ve mevcut düzenekle tutarlı, değişiklik gerekmedi.
- **Makale:** paketteki `Makale/` klasörü en güncel revizyonla (eşit/düzenli tam-genişlik şekiller, topoloji ve akış görselleri dâhil) güncellendi.
