# Nmap 7.98 scan initiated Sat Nov 28 09:54:25 2026 as: nmap -n -Pn -sT -sV --version-light --max-retries 1 --host-timeout 240s -p 80,443,10001,10043,10068,10069,10076,10084,10088,10095,10118,10125,10130,10145,10146,10156,10166,10173,10177,10178,10184,10191,10192,10193,10194,10195,10199,10201,10203,10205,10208,10210,10214,10215,10221,10222,10226,10231,10234,10236,10237,10238,10240,10250,10252,10254,10255,10256,10257,10261,10262,10263,10264,10265,10267,10277,10280,10281,10282,10283,10284,10294,10302,10305,10312,10313,10315,10317,10321,10324,10327,10329,10333,10335,10341,10343,10346,10347,10348,10350,10351,10355,10358,10359,10363,10366,10368,10370,10371,10372,10377,10378,10382,10384,10388,10391,10393,10397,10400,10403,10404,22222 -oN results/116.202.6.71.sv 116.202.6.71
Warning: 116.202.6.71 giving up on port because retransmission cap hit (1).
Nmap scan report for 116.202.6.71
Host is up (0.11s latency).

PORT      STATE    SERVICE         VERSION
80/tcp    open     http?           Golang net/http server
443/tcp   open     ssl/https?
10001/tcp open     ssl/scp-config?
10043/tcp open     unknown
10068/tcp open     unknown
10069/tcp open     unknown
10076/tcp filtered unknown
10084/tcp open     unknown
10088/tcp filtered unknown
10095/tcp open     unknown
10118/tcp open     unknown
10125/tcp open     cimple?
10130/tcp open     unknown
10145/tcp open     tcpwrapped
10146/tcp open     tcpwrapped
10156/tcp open     ssh             OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10166/tcp open     unknown
10173/tcp open     unknown
10177/tcp open     ssh             OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10178/tcp open     unknown
10184/tcp open     unknown
10191/tcp filtered unknown
10192/tcp open     unknown
10193/tcp open     unknown
10194/tcp open     ssh             OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10195/tcp open     ssl/unknown
10199/tcp open     ssl/unknown
10201/tcp open     ssh             OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10203/tcp open     ssh             OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10205/tcp filtered unknown
10208/tcp open     ssl/unknown
10210/tcp open     unknown
10214/tcp open     ssh             OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10215/tcp open     unknown
10221/tcp open     unknown
10222/tcp open     unknown
10226/tcp open     unknown
10231/tcp open     unknown
10234/tcp open     unknown
10236/tcp open     unknown
10237/tcp open     unknown
10238/tcp open     tcpwrapped
10240/tcp open     tcpwrapped
10250/tcp open     tcpwrapped
10252/tcp open     tcpwrapped
10254/tcp filtered unknown
10255/tcp open     tcpwrapped
10256/tcp open     tcpwrapped
10257/tcp open     tcpwrapped
10261/tcp open     tcpwrapped
10262/tcp open     tcpwrapped
10263/tcp open     tcpwrapped
10264/tcp open     tcpwrapped
10265/tcp open     tcpwrapped
10267/tcp open     tcpwrapped
10277/tcp open     tcpwrapped
10280/tcp open     tcpwrapped
10281/tcp open     tcpwrapped
10282/tcp open     tcpwrapped
10283/tcp open     tcpwrapped
10284/tcp open     tcpwrapped
10294/tcp open     tcpwrapped
10302/tcp open     tcpwrapped
10305/tcp open     tcpwrapped
10312/tcp open     tcpwrapped
10313/tcp open     tcpwrapped
10315/tcp open     tcpwrapped
10317/tcp open     tcpwrapped
10321/tcp open     tcpwrapped
10324/tcp open     tcpwrapped
10327/tcp open     tcpwrapped
10329/tcp open     tcpwrapped
10333/tcp open     tcpwrapped
10335/tcp open     tcpwrapped
10341/tcp open     tcpwrapped
10343/tcp open     tcpwrapped
10346/tcp open     tcpwrapped
10347/tcp open     tcpwrapped
10348/tcp open     tcpwrapped
10350/tcp open     tcpwrapped
10351/tcp open     tcpwrapped
10355/tcp open     tcpwrapped
10358/tcp open     tcpwrapped
10359/tcp open     tcpwrapped
10363/tcp open     tcpwrapped
10366/tcp open     tcpwrapped
10368/tcp open     tcpwrapped
10370/tcp open     tcpwrapped
10371/tcp open     tcpwrapped
10372/tcp open     tcpwrapped
10377/tcp open     tcpwrapped
10378/tcp open     tcpwrapped
10382/tcp open     tcpwrapped
10384/tcp open     tcpwrapped
10388/tcp open     tcpwrapped
10391/tcp open     tcpwrapped
10393/tcp open     tcpwrapped
10397/tcp open     tcpwrapped
10400/tcp open     tcpwrapped
10403/tcp open     tcpwrapped
10404/tcp open     tcpwrapped
22222/tcp open     tcpwrapped
Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel

Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .
# Nmap done at Sat Nov 28 09:55:03 2026 -- 1 IP address (1 host up) scanned in 37.80 seconds
