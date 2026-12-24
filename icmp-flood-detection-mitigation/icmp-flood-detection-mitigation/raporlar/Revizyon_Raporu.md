# Revizyon Raporu — ICMP Flood Makalesi (TR Dizin Hedefi)

Bu rapor, değerlendirme/talimat dosyasındaki maddelerin tek tek nasıl ele alındığını
özetler. Temel ilke: **yeni deney yapılmamış, hiçbir sayısal sonuç değiştirilmemiş,
uydurma veri/kaynak kullanılmamıştır.** Mevcut verilerle tamamlanamayan konular
sınırlılık veya gelecek çalışma olarak işaretlenmiştir.

## 1. Çalışmanın sınırları (yeni deney yok)
- Mevcut deney sonuçları aynen korundu (RTT, %98,1 ICMP, 9264 pps, 57.831/57.831,
  %99,24 drop, F1 değerleri). Yeni ölçüm/istatistik üretilmedi.
- Yalnızca mevcut verilerden matematiksel olarak doğrulanabilen değerler kullanıldı.

## 2. Akademik literatür geliştirildi
- Kaynakça 14'ten **25'e** çıkarıldı. Eklenen kaynakların tamamı gerçek ve
  doğrulanabilir hakemli yayınlardır; DOI'ler arama sonuçlarından alınmıştır.
- 2021–2026 aralığından eklenenler: Ali ve ark. 2023 (doi:10.3390/app13053183);
  Najafimehr ve ark. 2023 (doi:10.1002/eng2.12697); Apostu ve ark. 2025
  (arXiv:2503.17867); Aladaileh ve ark. 2022 (doi:10.3390/app12126127) ve 2023
  (doi:10.3390/app13020775); Tsobdjou ve ark. 2022 (IEEE TNSM 19(2):1679–1689);
  Ding ve ark. 2022 (IEEE TDSC 19(6):4019–4031); Elsayed ve ark. 2022 (IEEE TCCN).
  Temel yöntem kaynakları: Čisar & Maravić Čisar 2019 (doi:10.2298/FUEE1902249C);
  Münz & Carle 2008; Tang ve ark. 2014 (doi:10.1155/2014/496376).
- Not: Birkaç IEEE kaynağı için DOI yerine cilt/sayı/sayfa verildi; yayınların
  nihai gönderimden önce kütüphane üzerinden bir kez daha doğrulanması önerilir.

## 3. Yeni "İlgili Çalışmalar" bölümü
- Bağımsız **III. İlgili Çalışmalar** bölümü eklendi. Önceki çalışmaların amaçları,
  yöntemleri ve sınırlılıkları karşılaştırıldı; bu araştırmanın literatürdeki yeri
  (hafif, tekrarlanabilir, basit eşiklerin doğrudan karşılaştırması + uç-nokta
  savunması) gerekçelendirildi.

## 4. Metodoloji geliştirildi
- Donanım/yazılım ve yapılandırma sistematik yazıldı (i5-1340P, Kali 6.18.12,
  hping3 3.0.0-alpha-2, Wireshark/tshark 4.6.4, iptables; Host-only ağ, üç rol).
- Belgelenmeyen ayrıntılar (RAM, tam VMware sürümü) **tahmin edilmedi**, sınırlılık
  olarak belirtildi. Etiketleme/manifest ve zaman bazlı kalibrasyon/test ayrımı
  açıklandı.

## 5. Bulgular akademik olarak güçlendirildi
- Dört algoritmanın performans farkları; sabit eşiğin bu ortamda neden üstün olduğu;
  EWMA'nın yüksek FPR'si; hareketli ortalama ve Z-score'un sınırlılıkları yorumlandı.
- F1/Precision/Recall/FPR'nin anlamı ve Friedman + Kendall's W sonuçlarının ne ifade
  ettiği açıklandı. **Sayısal sonuçlar değiştirilmedi.**

## 6. Savunma yönteminin sınırlılıkları
- Global hız sınırlamanın avantaj/dezavantajları, meşru trafiğe etkisi, IP sahteciliği
  karşısındaki zayıflığı ve gerçek DDoS'taki sorunları tartışıldı.
- **Global vs hashlimit karşılaştırması yapılmadı** (yeni deney gerektirir); hashlimit
  yalnızca gelecek çalışma olarak konumlandırıldı.

## 7. Tartışma ve Sonuç güçlendirildi
- Tartışma bulguları literatürle ilişkilendirir; sonuçların hangi koşulda geçerli
  olduğu/genellenemeyeceği belirtildi. Sonuç bölümü amaç–yöntem–bulgu–katkı–sınırlılık–
  gelecek çalışma bütünlüğünde yazıldı. Tek kaynaklı deneyden çok kaynaklı DDoS'a kesin
  genelleme yapılmadı.

## 8. Şekiller ve tablolar
- Beş şekil tutarlı numaralandırıldı (Şekil 1–5); eksen/birim ve açıklamalar gözden
  geçirildi; metinde her şeklin neyi gösterdiği açıklandı. Yeni deney verisine dayanan
  grafik üretilmedi.

## 9. Akademik dil ve biçim
- Metin akademik Türkçeye göre düzenlendi; TR/EN özet tutarlı hâle getirildi; anahtar
  kelimeler ve başlık kapsamla uyumlandı; kaynak biçimi tekilleştirildi.

## 10. YENİ DENEY GEREKTİREN ve YAPILMAYAN maddeler (açık işaret)
- Global ve kaynak-başlı (hashlimit) hız sınırlama karşılaştırması. → Gelecek çalışma.
- Saldırı sürerken meşru istemci erişilebilirliğinin eş zamanlı ölçümü. → Gelecek çalışma.
- Çok kaynaklı/DDoS senaryoları ve düşük hızlı saldırılarda uyarlamalı tespit. → Gelecek çalışma.

Bu maddeler makale metninde de Sınırlılıklar/Gelecek Çalışmalar altında açıkça belirtilmiştir.

---

# İkinci Revizyon Turu — Ek Değişiklikler

Bu tur da **yeni deney/veri/kaynak üretmeden**, mevcut sonuçlara sadık kalınarak yapıldı.

- **Tablo I genişletildi.** Mevcut analiz çıktılarından (detection_per_run.csv, 15 tekrar)
  hesaplanan **Accuracy, Precision, Recall, FNR** sütunları eklendi; F1, FPR ve gecikme
  korundu. F1 %95 güven aralıkları tablo altına not olarak taşındı. Precision'ın üç
  yöntemde 1,000 olması (FPR=0 kaynaklı) açıklandı. Hiçbir değer uydurulmadı; tümü
  mevcut koddan yeniden hesaplanabilir.
- **İstatistiksel analiz** güçlendirildi: Friedman testinin F1 üzerinden yapıldığı, 15
  bağımsız tekrarın eşleştirilmiş değerlendirmedeki rolü ve Kendall's W=1,0'ın anlamı
  (tüm tekrarlarda aynı sıralama) açıklandı. χ²(3)=45, p<0,001, W=1,0 değerleri korundu.
- **Atıf düzeltmesi:** metindeki "Sayed ve ark. [22]" ifadesi, kaynakçadaki ilk yazara
  uygun olarak **"Elsayed ve ark. [22]"** yapıldı. Tüm metin içi atıflar [1]–[25]
  kaynakçayla eşleştirildi; kaynakçada olmayan atıf yok, atıfsız kaynak yok.
- **Şekiller** 200 dpi'ye yükseltildi; eksen adları/birimleri tutarlı Türkçeleştirildi;
  başlıklar akademik dile uygunlaştırıldı. Şekil 2, Tablo I ile aynı hassasiyette (0,985
  vb.) gösterildi. Şekil 5 açıklamasında paket kaybının hping3 gönderilen/alınan
  sayaçlarına dayandığı belirtildi. Şekil 1, aynı kayıttan (02_saldiri_icmp.pcapng)
  yüksek çözünürlüklü biçimde yeniden çizildi; **temsil edilen veri değişmedi.**
- **Yöntem:** yazılım sürümleri (hping3 3.0.0-alpha-2, Wireshark/tshark 4.6.4, Kali
  6.18.12) verildi; RAM ve VM kaynak tahsisi mevcut dosyalarda **belgelenmediği için
  uydurulmadı**, sınırlılık olarak bırakıldı.

## Son kontrol (talimattaki 9. madde)
1. Sayısal sonuçlar ilk dosyayla aynı — evet (RTT, %98,1, 9264, 57.831, %99,24, F1'ler).
2. Deney sayısı/tekrarları (15) korundu — evet.
3. Yeni/doğrulanmamış bilgi eklenmedi — Accuracy/Precision/Recall/FNR mevcut veriden
   hesaplandı; başka yeni veri yok.
4. Tablo–grafik uyumu — Şekil 2 F1 değerleri Tablo I ile aynı.
5. Atıf–kaynakça eşleşmesi — sağlandı (Elsayed düzeltmesi dahil).
6. Teknik terimler tutarlı.
7. Bilimsel katkı açıkça belirtildi (Giriş ve Sonuç).
8. Yeni deney/ölçüm yapılmadı.

## Biçim
- Makale IEEE iki sütun formatında hazırlandı (başlık/yazar tam genişlik, gövde iki sütun,
  geniş Tablo I iki sütunu kaplar, 10 pt Times New Roman, Roman rakamlı ortalı başlıklar).
