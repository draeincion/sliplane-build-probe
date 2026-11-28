# Nmap 7.98 scan initiated Sat Nov 28 15:18:07 2026 as: nmap -n -Pn -sT -sV --version-light --max-retries 1 --host-timeout 240s -p 80,443,10001,10043,10068,10069,10076,10084,10088,10095,10118,10125,10130,10145,10146,10156,10166,10173,10177,10178,10184,10191,10192,10193,10194,10195,10199,10201,10203,10205,10208,10210,10214,10215,10221,10222,10226,10231,10234,10236,10237,10238,10240,10250,10252,10254,10255,10256,10257,10261,10262,10263,10264,10265,10267,10277,10280,10281,10282,10283,10284,10294,10302,10305,10312,10313,10315,10317,10321,10324,10327,10329,10333,10335,10341,10343,10346,10347,10348,10350,10351,10355,10358,10359,10363,10366,10368,10370,10371,10372,10377,10378,10382,10384,10388,10391,10393,10397,10400,10403,10404,22222 -oN results/116.202.6.71.sv 116.202.6.71
Warning: 116.202.6.71 giving up on port because retransmission cap hit (1).
Nmap scan report for 116.202.6.71
Host is up (0.12s latency).

PORT      STATE    SERVICE           VERSION
80/tcp    open     http              Golang net/http server
443/tcp   open     ssl/https?
10001/tcp open     ssl/scp-config?
10043/tcp open     unknown
10068/tcp open     unknown
10069/tcp open     unknown
10076/tcp open     tcpwrapped
10084/tcp open     unknown
10088/tcp open     unknown
10095/tcp open     unknown
10118/tcp open     unknown
10125/tcp open     cimple?
10130/tcp open     unknown
10145/tcp open     tcpwrapped
10146/tcp open     tcpwrapped
10156/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10166/tcp open     redis             Redis key-value store
10173/tcp open     unknown
10177/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10178/tcp open     unknown
10184/tcp open     unknown
10191/tcp open     ssl/unknown
10192/tcp open     unknown
10193/tcp open     unknown
10194/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10195/tcp open     ssl/unknown
10199/tcp open     ssl/unknown
10201/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10203/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10205/tcp open     ssl/unknown
10208/tcp open     ssl/unknown
10210/tcp open     ssl/unknown
10214/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10215/tcp open     ssl/unknown
10221/tcp open     unknown
10222/tcp open     unknown
10226/tcp open     unknown
10231/tcp open     unknown
10234/tcp open     unknown
10236/tcp open     unknown
10237/tcp open     unknown
10238/tcp open     ssl/unknown
10240/tcp open     unknown
10250/tcp open     unknown
10252/tcp open     ssl/apollo-relay?
10254/tcp open     unknown
10255/tcp open     ssl/unknown
10256/tcp open     ssl/unknown
10257/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10261/tcp filtered tile-ml
10262/tcp open     unknown
10263/tcp open     ssl/unknown
10264/tcp open     ssl/unknown
10265/tcp open     unknown
10267/tcp open     unknown
10277/tcp open     ssl/unknown
10280/tcp open     ssl/unknown
10281/tcp open     ssl/unknown
10282/tcp open     unknown
10283/tcp open     unknown
10284/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10294/tcp open     ssl/unknown
10302/tcp open     ssl/unknown
10305/tcp open     ssl/unknown
10312/tcp open     ssl/unknown
10313/tcp open     redis             Redis key-value store
10315/tcp open     unknown
10317/tcp open     ssl/unknown
10321/tcp open     tcpwrapped
10324/tcp open     unknown
10327/tcp open     ssl/unknown
10329/tcp open     unknown
10333/tcp open     ssl/unknown
10335/tcp open     ssl/unknown
10341/tcp open     unknown
10343/tcp open     unknown
10346/tcp open     unknown
10347/tcp open     ssh               OpenSSH 10.2 (protocol 2.0)
10348/tcp open     unknown
10350/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10351/tcp open     ssl/unknown
10355/tcp open     unknown
10358/tcp open     ssl/unknown
10359/tcp open     unknown
10363/tcp open     ssl/unknown
10366/tcp open     ssl/unknown
10368/tcp open     unknown
10370/tcp open     ssh               OpenSSH 9.2p1 Debian 2+deb12u3 (protocol 2.0)
10371/tcp open     ssl/unknown
10372/tcp open     ssl/unknown
10377/tcp open     ssl/unknown
10378/tcp open     ssl/unknown
10382/tcp open     ssl/unknown
10384/tcp open     ssl/unknown
10388/tcp open     ssl/unknown
10391/tcp open     unknown
10393/tcp open     ssl/unknown
10397/tcp open     ssl/unknown
10400/tcp open     ssl/unknown
10403/tcp open     ssl/unknown
10404/tcp open     unknown
22222/tcp open     ssh               Golang x/crypto/ssh server (protocol 2.0)
6 services unrecognized despite returning data. If you know the service/version, please submit the following fingerprints at https://nmap.org/cgi-bin/submit.cgi?new-service :
==============NEXT SERVICE FINGERPRINT (SUBMIT INDIVIDUALLY)==============
SF-Port10095-TCP:V=7.98%I=2%D=11/28%Time=6B0AF0BC%P=x86_64-pc-linux-gnu%r(
SF:GetRequest,30B3,"HTTP/1\.1\x20200\x20OK\r\nAccept-Ranges:\x20bytes\r\nC
SF:ache-Control:\x20public,\x20max-age=86400\r\nLast-Modified:\x20Sun,\x20
SF:03\x20May\x202026\x2013:20:47\x20GMT\r\nETag:\x20W/\"2f8c-19dedffa6ed\"
SF:\r\nContent-Type:\x20text/html;\x20charset=utf-8\r\nContent-Length:\x20
SF:12172\r\nVary:\x20Accept-Encoding\r\nDate:\x20Sat,\x2028\x20Nov\x202026
SF:\x2015:18:19\x20GMT\r\nConnection:\x20close\r\n\r\n<!DOCTYPE\x20html>\n
SF:<html\x20lang=\"en\">\n\t<head>\n\t\t<script\x20type=\"module\"\x20cros
SF:sorigin\x20src=\"/assets/polyfills-DTT6QeZ2\.js\"></script>\n\n\t\t<met
SF:a\x20charset=\"utf-8\"\x20/>\n\t\t<meta\x20http-equiv=\"X-UA-Compatible
SF:\"\x20content=\"IE=edge\"\x20/>\n\t\t<meta\x20name=\"viewport\"\x20cont
SF:ent=\"width=device-width,initial-scale=1\.0\"\x20/>\n\t\t<link\x20rel=\
SF:"icon\"\x20href=\"/favicon\.ico\"\x20/>\n\t\t<meta\x20name=\"n8n:config
SF::rest-endpoint\"\x20content=\"cmVzdA==\"><meta\x20name=\"n8n:config:sen
SF:try\"\x20content=\"eyJkc24iOiIiLCJlbnZpcm9ubWVudCI6ImRldmVsb3BtZW50Iiwi
SF:cmVsZWFzZSI6Im44bkAxLjExOC4xIn0=\">\n\t\t<link\x20rel=\"stylesheet\"\x2
SF:0href=\"/static/prefers-color-scheme\.css\">\n\t\t<script\x20src=\"/sta
SF:tic/base-")%r(SSLSessionReq,2F,"HTTP/1\.1\x20400\x20Bad\x20Request\r\nC
SF:onnection:\x20close\r\n\r\n")%r(TLSSessionReq,2F,"HTTP/1\.1\x20400\x20B
SF:ad\x20Request\r\nConnection:\x20close\r\n\r\n");
==============NEXT SERVICE FINGERPRINT (SUBMIT INDIVIDUALLY)==============
SF-Port10238-TCP:V=7.98%T=SSL%I=2%D=11/28%Time=6B0AF0D0%P=x86_64-pc-linux-
SF:gnu%r(GetRequest,1C0,"HTTP/1\.1\x20404\x20Not\x20Found\r\nX-Request-Id:
SF:\x204156c53b-36e3-4ecd-bce3-57339e2e30c7\r\nCache-Control:\x20no-store\
SF:r\nX-Content-Type-Options:\x20nosniff\r\nStrict-Transport-Security:\x20
SF:max-age=31536000\r\nContent-Type:\x20application/json;\x20charset=utf-8
SF:\r\nContent-Length:\x20143\r\nDate:\x20Sat,\x2028\x20Nov\x202026\x2015:
SF:18:39\x20GMT\r\nConnection:\x20close\r\n\r\n{\"error\":{\"code\":\"not_
SF:found\",\"message\":\"Not\x20found\",\"requestId\":\"4156c53b-36e3-4ecd
SF:-bce3-57339e2e30c7\",\"retryAfterSeconds\":null,\"details\":null}}");
==============NEXT SERVICE FINGERPRINT (SUBMIT INDIVIDUALLY)==============
SF-Port10254-TCP:V=7.98%I=2%D=11/28%Time=6B0AF0C8%P=x86_64-pc-linux-gnu%r(
SF:GetRequest,3570,"HTTP/1\.1\x20200\x20OK\r\nAccept-Ranges:\x20bytes\r\nC
SF:ache-Control:\x20public,\x20max-age=0\r\nLast-Modified:\x20Wed,\x2014\x
SF:20Oct\x202026\x2004:40:34\x20GMT\r\nETag:\x20W/\"fc3c-1a138b64dd0\"\r\n
SF:Content-Type:\x20text/html;\x20charset=utf-8\r\nContent-Length:\x206457
SF:2\r\nDate:\x20Sat,\x2028\x20Nov\x202026\x2015:18:32\x20GMT\r\nConnectio
SF:n:\x20close\r\n\r\n<!DOCTYPE\x20html><html\x20lang=\"de\"><head><meta\x
SF:20charset=\"utf-8\"><meta\x20name=\"viewport\"\x20content=\"width=devic
SF:e-width,\x20initial-scale=1\"><title>Mixing\x20&amp;\x20Mastering\x20\[
SF:berlin\x20baby\]</title><meta\x20name=\"description\"\x20content=\"Deut
SF:schrap\x20Vocal-Mixing\x20aus\x20Berlin\.\x20Mix\x20&amp;\x20Master\x20
SF:ab\x2079\x20\xe2\x82\xac\.\x20Hook\x20kostenlos\x20testen\.\"><meta\x20
SF:name=\"robots\"\x20content=\"noindex,\x20nofollow\"><link\x20rel=\"cano
SF:nical\"\x20href=\"https://berlinbaby\.art/\"><link\x20rel=\"icon\"\x20h
SF:ref=\"/favicon\.svg\"\x20type=\"image/svg\+xml\"><meta\x20name=\"theme-
SF:color\"\x20content=\"#d6d3cc\"><meta\x20property=\"og:type\"\x20content
SF:=\"website\"><meta\x20property=\"og:title\"\x20content=\"Mixing\x20&amp
SF:;\x20Mastering\x20\[berlin\x20baby\]\"><meta\x20property")%r(SSLSession
SF:Req,2F,"HTTP/1\.1\x20400\x20Bad\x20Request\r\nConnection:\x20close\r\n\
SF:r\n")%r(TLSSessionReq,2F,"HTTP/1\.1\x20400\x20Bad\x20Request\r\nConnect
SF:ion:\x20close\r\n\r\n");
==============NEXT SERVICE FINGERPRINT (SUBMIT INDIVIDUALLY)==============
SF-Port10262-TCP:V=7.98%I=2%D=11/28%Time=6B0AF0CB%P=x86_64-pc-linux-gnu%r(
SF:GetRequest,3570,"HTTP/1\.1\x20200\x20OK\r\nAccept-Ranges:\x20bytes\r\nC
SF:ache-Control:\x20public,\x20max-age=86400\r\nLast-Modified:\x20Sat,\x20
SF:14\x20Nov\x202026\x2016:45:14\x20GMT\r\nETag:\x20W/\"5fa7-1a1daf2e89c\"
SF:\r\nContent-Type:\x20text/html;\x20charset=utf-8\r\nContent-Length:\x20
SF:24487\r\nVary:\x20Accept-Encoding\r\nDate:\x20Sat,\x2028\x20Nov\x202026
SF:\x2015:18:33\x20GMT\r\nConnection:\x20close\r\n\r\n<!DOCTYPE\x20html>\n
SF:<html\x20lang=\"en\">\n\t<head>\n\t\t<meta\x20charset=\"utf-8\"\x20/>\n
SF:\t\t<meta\x20http-equiv=\"X-UA-Compatible\"\x20content=\"IE=edge\"\x20/
SF:>\n\t\t<meta\x20name=\"viewport\"\x20content=\"width=device-width,initi
SF:al-scale=1\.0\"\x20/>\n\t\t<link\x20rel=\"icon\"\x20href=\"/favicon\.ic
SF:o\"\x20/>\n\t\t<meta\x20name=\"n8n:config:rest-endpoint\"\x20content=\"
SF:cmVzdA==\"><meta\x20name=\"n8n:config:sentry\"\x20content=\"eyJkc24iOiI
SF:iLCJlbnZpcm9ubWVudCI6ImRldmVsb3BtZW50IiwicmVsZWFzZSI6Im44bkAyLjM1LjcifQ
SF:==\">\n\t\t<link\x20rel=\"stylesheet\"\x20href=\"/static/prefers-color-
SF:scheme\.css\">\n\t\t<script\x20src=\"/static/base-path\.js\"\x20type=\"
SF:text/javascript\"></script>\n\t\t<script\x20src=\"/static/posthog\.init
SF:\.js\"\x20t")%r(SSLSessionReq,2F,"HTTP/1\.1\x20400\x20Bad\x20Request\r\
SF:nConnection:\x20close\r\n\r\n")%r(TLSSessionReq,2F,"HTTP/1\.1\x20400\x2
SF:0Bad\x20Request\r\nConnection:\x20close\r\n\r\n");
==============NEXT SERVICE FINGERPRINT (SUBMIT INDIVIDUALLY)==============
SF-Port10265-TCP:V=7.98%I=2%D=11/28%Time=6B0AF0CB%P=x86_64-pc-linux-gnu%r(
SF:GetRequest,1650,"HTTP/1\.1\x20200\x20OK\r\nX-Content-Type-Options:\x20n
SF:osniff\r\nReferrer-Policy:\x20strict-origin-when-cross-origin\r\nX-Fram
SF:e-Options:\x20DENY\r\nPermissions-Policy:\x20camera=\(\),\x20microphone
SF:=\(\),\x20geolocation=\(\),\x20interest-cohort=\(\)\r\nVary:\x20rsc,\x2
SF:0next-router-state-tree,\x20next-router-prefetch,\x20next-router-segmen
SF:t-prefetch,\x20Accept-Encoding\r\nLink:\x20</_next/static/media/797e433
SF:ab948586e-s\.p\.0r6juujl39pe6\.woff2>;\x20rel=preload;\x20as=\"font\";\
SF:x20crossorigin=\"\";\x20type=\"font/woff2\",\x20</_next/static/media/ca
SF:a3a2e1cccd8315-s\.p\.0wgildi0cnwt9\.woff2>;\x20rel=preload;\x20as=\"fon
SF:t\";\x20crossorigin=\"\";\x20type=\"font/woff2\"\r\nCache-Control:\x20p
SF:rivate,\x20no-cache,\x20no-store,\x20max-age=0,\x20must-revalidate\r\nC
SF:ontent-Type:\x20text/html;\x20charset=utf-8\r\nDate:\x20Sat,\x2028\x20N
SF:ov\x202026\x2015:18:34\x20GMT\r\nConnection:\x20close\r\n\r\n<!DOCTYPE\
SF:x20html><html\x20lang=\"de\"\x20class=\"geist_deef94d5-module__Sms4YG__
SF:variable\x20geist_mono_1bf8cbf6-module__FlyLvG__variable\x20h-full\x20a
SF:ntialiased\"><head><meta\x20charSet=\"utf-8")%r(SSLSessionReq,2F,"HTTP/
SF:1\.1\x20400\x20Bad\x20Request\r\nConnection:\x20close\r\n\r\n")%r(TLSSe
SF:ssionReq,2F,"HTTP/1\.1\x20400\x20Bad\x20Request\r\nConnection:\x20close
SF:\r\n\r\n");
==============NEXT SERVICE FINGERPRINT (SUBMIT INDIVIDUALLY)==============
SF-Port10315-TCP:V=7.98%I=2%D=11/28%Time=6B0AF0D1%P=x86_64-pc-linux-gnu%r(
SF:GetRequest,37C8,"HTTP/1\.1\x20200\x20OK\r\nAccept-Ranges:\x20bytes\r\nC
SF:ache-Control:\x20public,\x20max-age=86400\r\nLast-Modified:\x20Sat,\x20
SF:14\x20Nov\x202026\x2016:52:49\x20GMT\r\nETag:\x20W/\"5fa7-1a1daf9d92d\"
SF:\r\nContent-Type:\x20text/html;\x20charset=utf-8\r\nContent-Length:\x20
SF:24487\r\nVary:\x20Accept-Encoding\r\nDate:\x20Sat,\x2028\x20Nov\x202026
SF:\x2015:18:39\x20GMT\r\nConnection:\x20close\r\n\r\n<!DOCTYPE\x20html>\n
SF:<html\x20lang=\"en\">\n\t<head>\n\t\t<meta\x20charset=\"utf-8\"\x20/>\n
SF:\t\t<meta\x20http-equiv=\"X-UA-Compatible\"\x20content=\"IE=edge\"\x20/
SF:>\n\t\t<meta\x20name=\"viewport\"\x20content=\"width=device-width,initi
SF:al-scale=1\.0\"\x20/>\n\t\t<link\x20rel=\"icon\"\x20href=\"/favicon\.ic
SF:o\"\x20/>\n\t\t<meta\x20name=\"n8n:config:rest-endpoint\"\x20content=\"
SF:cmVzdA==\"><meta\x20name=\"n8n:config:sentry\"\x20content=\"eyJkc24iOiI
SF:iLCJlbnZpcm9ubWVudCI6ImRldmVsb3BtZW50IiwicmVsZWFzZSI6Im44bkAyLjM1LjcifQ
SF:==\">\n\t\t<link\x20rel=\"stylesheet\"\x20href=\"/static/prefers-color-
SF:scheme\.css\">\n\t\t<script\x20src=\"/static/base-path\.js\"\x20type=\"
SF:text/javascript\"></script>\n\t\t<script\x20src=\"/static/posthog\.init
SF:\.js\"\x20t")%r(SSLSessionReq,2F,"HTTP/1\.1\x20400\x20Bad\x20Request\r\
SF:nConnection:\x20close\r\n\r\n")%r(TLSSessionReq,2F,"HTTP/1\.1\x20400\x2
SF:0Bad\x20Request\r\nConnection:\x20close\r\n\r\n");
Service Info: OS: Linux; CPE: cpe:/o:linux:linux_kernel

Service detection performed. Please report any incorrect results at https://nmap.org/submit/ .
# Nmap done at Sat Nov 28 15:18:54 2026 -- 1 IP address (1 host up) scanned in 46.90 seconds
