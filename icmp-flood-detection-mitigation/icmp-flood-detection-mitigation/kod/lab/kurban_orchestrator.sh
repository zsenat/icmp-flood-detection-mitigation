#!/bin/bash
# ============================================================================
# KURBAN (victim) orchestrator — ICMP Flood deneyi v2
# 3 kosul (none / global / hashlimit) x N tekrar, SSH ile tam otomatik.
# Bu script SADECE kurban makinede calisir ve saldirgan + mesru makineyi
# SSH uzerinden tetikler. Tum zaman damgalari kurban saatinden alinir, boylece
# etiketler (manifest) ile paket yakalama ayni saati paylasir.
#
# Kurulum: once setup_ssh.md adimlarini uygula (parolasiz SSH sart).
# Calistirma:  ./kurban_orchestrator.sh
# ============================================================================
set -u

# ---------------------- AYARLAR (kendine gore degistir) ---------------------
VICTIM_IP=192.168.17.129          # kurban (bu makine) IP
ATTACKER=sena@192.168.17.128      # saldirgan  kullanici@ip
LEGIT=sena@192.168.17.130         # mesru istemci kullanici@ip  (klon)
IFACE=eth0                        # yakalama arayuzu
N=5                               # her kosul icin tekrar sayisi
CONDITIONS="none global hashlimit"

BASELINE=10                       # saldiri oncesi normal faz (sn)
PHASE=15                          # her hiz fazi suresi (sn)
GAP=8                             # fazlar arasi bekleme (sn)
WARMUP=2                          # yakalama otursun diye bekleme (sn)
# toplam yakalama suresi
CAP=$(( WARMUP + BASELINE + 3*(PHASE+GAP) + 2 ))
# ---------------------------------------------------------------------------

ROOT=~/icmp_v2
mkdir -p "$ROOT"/{pcap,veriler,loglar}
PH="$ROOT/phases.csv"             # faz-duzeyi manifest (etiketleme icin)
RUNS="$ROOT/runs.csv"             # kosu-duzeyi manifest
[ -f "$PH" ]   || echo "experiment_id,condition,rep,phase,rate_pps,label,t_start,t_end" > "$PH"
[ -f "$RUNS" ] || echo "experiment_id,condition,rep,capture,cpu,legit_ping,iptables_after,t_run_start,t_run_end" > "$RUNS"

now(){ date +%s.%N; }

apply_rules(){ # $1 = kosul; kurallari sifirdan kurar, sayaclar temiz baslar
  sudo iptables -F INPUT
  case "$1" in
    none) : ;;  # savunmasiz
    global)
      sudo iptables -A INPUT -p icmp --icmp-type echo-request \
        -m limit --limit 10/second --limit-burst 20 -j ACCEPT
      sudo iptables -A INPUT -p icmp --icmp-type echo-request -j DROP ;;
    hashlimit)
      sudo iptables -A INPUT -p icmp --icmp-type echo-request \
        -m hashlimit --hashlimit-name icmpf --hashlimit-mode srcip \
        --hashlimit-upto 10/second --hashlimit-burst 20 -j ACCEPT
      sudo iptables -A INPUT -p icmp --icmp-type echo-request -j DROP ;;
  esac
}

ratemap(){ case "$1" in 100) echo u10000;; 1000) echo u1000;; 10000) echo u100;; esac; }

echo "[*] Toplam: $(echo $CONDITIONS | wc -w) kosul x $N tekrar, yakalama ${CAP}s/kosu"
for COND in $CONDITIONS; do
  echo "=== KOSUL: $COND ==="
  for rep in $(seq 1 "$N"); do
    ID="${COND}_rep${rep}"
    echo "  -> $ID"
    apply_rules "$COND"                 # kurallari tazele -> sayaclar 0
    pkill mpstat 2>/dev/null
    T0=$(now)

    mpstat 1 "$CAP" > "$ROOT/veriler/${ID}_cpu.txt" 2>/dev/null &
    sudo tshark -i "$IFACE" -f icmp -a duration:"$CAP" -w "/tmp/${ID}.pcap" >/dev/null 2>&1 &
    TSHARK=$!
    sleep "$WARMUP"

    # mesru istemci: tum pencere boyunca ping (arka planda), ciktisini burada sakla
    ssh -o StrictHostKeyChecking=accept-new "$LEGIT" \
        "ping -w $((CAP-WARMUP-2)) $VICTIM_IP" > "$ROOT/loglar/${ID}_mesru.txt" 2>&1 &

    # baseline alt-fazi (saldiri yok)
    bs=$(now); sleep "$BASELINE"; be=$(now)
    echo "$ID,$COND,$rep,baseline,0,0,$bs,$be" >> "$PH"

    for rate in 100 1000 10000; do
      gap=$(ratemap "$rate")
      ps=$(now)
      ssh "$ATTACKER" "sudo timeout -s INT $PHASE hping3 -1 -i $gap $VICTIM_IP" >/dev/null 2>&1
      pe=$(now)
      echo "$ID,$COND,$rep,r${rate},$rate,1,$ps,$pe" >> "$PH"
      gs=$(now); sleep "$GAP"; ge=$(now)
      echo "$ID,$COND,$rep,gap,0,0,$gs,$ge" >> "$PH"
    done

    wait "$TSHARK" 2>/dev/null
    sudo chown "$USER:$USER" "/tmp/${ID}.pcap" 2>/dev/null
    mv "/tmp/${ID}.pcap" "$ROOT/pcap/${ID}.pcap"
    sudo iptables -L INPUT -v -n -x > "$ROOT/veriler/${ID}_ipt.txt"
    T1=$(now)
    echo "$ID,$COND,$rep,pcap/${ID}.pcap,veriler/${ID}_cpu.txt,loglar/${ID}_mesru.txt,veriler/${ID}_ipt.txt,$T0,$T1" >> "$RUNS"
  done
done
sudo iptables -F INPUT
echo "[*] BITTI. Sonuclar: $ROOT  (pcap/, veriler/, loglar/, phases.csv, runs.csv)"
echo "[*] Paketle:  cd ~ && zip -r icmp_v2_sonuc.zip icmp_v2"
