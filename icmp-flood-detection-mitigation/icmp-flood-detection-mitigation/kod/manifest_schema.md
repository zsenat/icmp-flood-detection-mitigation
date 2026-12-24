# Manifest şeması

Orchestrator iki manifest üretir. Etiketler (saldırı/normal) **bu dosyalardaki
bağımsız zaman damgalarından** gelir, tespit algoritmasının çıktısından değil.

## phases.csv — faz düzeyi (etiketleme için)
Her koşunun alt fazları, kurban saatindeki epoch zaman damgalarıyla.

| Sütun | Açıklama |
| --- | --- |
| experiment_id | Koşu kimliği, `<kosul>_rep<N>` (ör. `global_rep3`) |
| condition | `none` / `global` / `hashlimit` |
| rep | Tekrar numarası |
| phase | `baseline` / `r100` / `r1000` / `r10000` / `gap` |
| rate_pps | Fazın nominal hızı (0 = saldırı yok) |
| label | 1 = saldırı penceresi, 0 = normal |
| t_start, t_end | Fazın epoch başlangıç/bitiş zamanı (saniye.nanosaniye) |

## runs.csv — koşu düzeyi
| Sütun | Açıklama |
| --- | --- |
| experiment_id | Koşu kimliği |
| condition, rep | Koşul ve tekrar |
| capture | PCAP yolu (`pcap/<id>.pcap`) |
| cpu | mpstat çıktısı (`veriler/<id>_cpu.txt`) |
| legit_ping | Meşru istemci ping logu (`loglar/<id>_mesru.txt`) |
| iptables_after | Koşu sonu iptables sayaçları (`veriler/<id>_ipt.txt`) |
| t_run_start, t_run_end | Koşunun epoch baş/bitiş zamanı |

## Ham veriyi değiştirme
PCAP/log/sayaç dosyaları ham olarak saklanır; analiz bunları yalnızca okur,
türetilmiş çıktılar `out/` altına yazılır. Eksik ölçümler boş (NA) kalır,
tahminle doldurulmaz.
