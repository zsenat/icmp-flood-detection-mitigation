# Ham PCAP kayıtları

Otomatik deneyin 15 ham paket kaydı (`none_rep1`…`hashlimit_rep5`, toplam ~217 MB)
boyutları nedeniyle bu Git deposuna dâhil edilmemiştir.

- Her dosya `runs.csv`'deki ilgili çalıştırmanın `capture` alanıyla eşleşir
  (ör. `pcap/none_rep1.pcap`).
- Analizi bu kayıtlardan sıfırdan üretmek için PCAP dosyalarını bu klasöre
  (`veri/pcap/`) yerleştirip `kod/analiz/run_all.py`'yi çalıştırın.
- Pencerelere indirgenmiş (işlenmiş) biçimleri `sonuclar/windows/` altında
  hazır bulunur; tablolar ve grafikler bunlardan yeniden üretilebilir.

Ham kayıtlara ihtiyaç duyarsanız depo sahibinden talep edebilirsiniz. İsteğe bağlı
olarak bu dosyalar **Git LFS** ile veya bir **GitHub Release** eki olarak da
yayımlanabilir.
