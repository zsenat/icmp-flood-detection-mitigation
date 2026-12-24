# Tek seferlik SSH kurulumu (parolasız erişim)

Orchestrator kurban makineden saldırgan ve meşru makineyi tetikler; bu yüzden
kurban → diğer iki makineye **parolasız SSH** gerekir. Üç makinede de SSH
sunucusu açık olmalı.

## 1. Her üç makinede SSH sunucusunu aç
```bash
sudo systemctl enable --now ssh
```

## 2. Ek script gerekmez
Orchestrator, saldırı (`hping3`) ve meşru ping (`ping`) komutlarını SSH üzerinden
doğrudan çağırır; saldırgan/meşru makinede ayrı bir script kurmana gerek yoktur.
Yalnızca bu iki makinede `hping3` ve `ping`'in kurulu olması yeterli.

## 3. Kurbanda anahtar üret ve iki makineye dağıt
```bash
ssh-keygen -t ed25519 -N "" -f ~/.ssh/id_ed25519   # zaten varsa atla
ssh-copy-id sena@192.168.17.128    # saldırgan
ssh-copy-id sena@192.168.17.130    # meşru istemci
```
IP/kullanıcıları kendi ortamına göre değiştir.

## 4. Parolasız sudo (timeout, hping3, iptables ve tshark için)
Orchestrator ve attack scripti `sudo` kullanır; parola sorarsa otomasyon durur.
Saldırı fazları saldırgan makinede `sudo timeout -s INT <süre> hping3 ...` biçiminde
çağrıldığından, `timeout` komutu da parolasız sudo listesinde olmalıdır; aksi hâlde
`sudo timeout` parola sorar ve otomasyon durur.
**Saldırgan** ve **kurban** makinede sadece gereken komutlar için parolasız sudo:
```bash
echo "$USER ALL=(ALL) NOPASSWD: /usr/sbin/iptables, /usr/bin/timeout, /usr/bin/hping3, /usr/bin/tshark, /usr/sbin/tshark" | sudo tee /etc/sudoers.d/icmp_deney
sudo chmod 440 /etc/sudoers.d/icmp_deney
```
(Yol farklıysa `which timeout hping3 tshark iptables` ile kontrol et.)

## 5. Doğrula
Kurbandan:
```bash
ssh sena@192.168.17.128 "sudo hping3 --version"   # parola sormadan çalışmalı
ssh sena@192.168.17.130 "echo ok"
```
İkisi de parolasız çalışıyorsa orchestrator'ı başlatabilirsin.
