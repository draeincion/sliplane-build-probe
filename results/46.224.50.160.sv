# Nmap 7.98 scan initiated Sat Nov 28 18:40:41 2026 as: nmap -n -Pn -sT -sV --version-light --max-retries 1 --host-timeout 240s -p 443,5432,22222 -oN results/46.224.50.160.sv 46.224.50.160
Nmap scan report for 46.224.50.160
Host is up (0.18s latency).

PORT      STATE SERVICE    VERSION
443/tcp   open  ssl/https?
5432/tcp  open  postgresql PostgreSQL DB 9.6.0 or later
22222/tcp open  ssh        Golang x/crypto/ssh server (protocol 2.0)

Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .
# Nmap done at Sat Nov 28 18:40:48 2026 -- 1 IP address (1 host up) scanned in 7.41 seconds
