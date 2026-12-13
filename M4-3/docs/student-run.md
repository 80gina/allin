# 일반 계정(student)에서 다시 실행한 결과

본인이 `student` 계정에서 `sudo`를 써서 실행한 출력 원문입니다(2026-12-13 04:37:29, 컨테이너 시각). 사용한 스크립트는 [직접실행.sh](../../M4-1/직접실행.sh)의 `part43`입니다.

앱을 끈 상태(수행 내역서 3번)와 CPU 부하(5번), 용량 교체(8번)는 이번에 다시 실행하지 않았습니다.

## 1. 배치와 권한

```text
$ sudo ls -l /home/agent-admin/agent-app/bin
total 16
-rwxr-x--- 1 agent-dev agent-core 1678 Dec 12 12:55 log-retention.sh
-rwxr-x--- 1 agent-dev agent-core 5054 Dec 10 15:07 monitor.sh
-rwxr-x--- 1 agent-dev agent-core 1802 Dec 12 12:56 report.sh
```

## 2. 정상 상태

```text
$ sudo -u agent-admin /home/agent-admin/agent-app/bin/monitor.sh; echo "종료 코드 $?"
====== SYSTEM MONITOR RESULT ======
[HEALTH CHECK]
Checking process ... [OK] (PID: 4990)
Checking port 15034 ... [OK]
[STATUS CHECK]
Checking firewall ... [OK]
[RESOURCE MONITORING]
CPU Usage : 4.8%
MEM Usage : 16.7%
DISK Used : 1%
[WARNING] MEM threshold exceeded (16.7% > 10%)
[INFO] Log appended: /var/log/agent-app/monitor.log
종료 코드 0
$ sudo -u agent-test bash -c /home/agent-admin/agent-app/bin/monitor.sh; echo "종료 코드 $?"
bash: line 1: /home/agent-admin/agent-app/bin/monitor.sh: Permission denied
종료 코드 126
```

## 4. 방화벽 비활성 상태

```text
$ sudo ufw disable
Firewall stopped and disabled on system startup
$ sudo -u agent-admin /home/agent-admin/agent-app/bin/monitor.sh; echo "종료 코드 $?"
====== SYSTEM MONITOR RESULT ======
[HEALTH CHECK]
Checking process ... [OK] (PID: 4990)
Checking port 15034 ... [OK]
[STATUS CHECK]
[WARNING] firewall inactive
[RESOURCE MONITORING]
CPU Usage : 4.4%
MEM Usage : 16.2%
DISK Used : 1%
[WARNING] MEM threshold exceeded (16.2% > 10%)
[INFO] Log appended: /var/log/agent-app/monitor.log
종료 코드 0
$ sudo ufw --force enable
Firewall is active and enabled on system startup
$ sudo ufw status | head -n 1
Status: active
```

## 6. 로그 누적

```text
$ sudo tail -n 4 /var/log/agent-app/monitor.log
[2026-12-13 04:36:02] PID:4990 CPU:5.3% MEM:15.6% DISK_USED:1%
[2026-12-13 04:37:02] PID:4990 CPU:1.8% MEM:17.2% DISK_USED:1%
[2026-12-13 04:37:30] PID:4990 CPU:4.8% MEM:16.7% DISK_USED:1%
[2026-12-13 04:37:33] PID:4990 CPU:4.4% MEM:16.2% DISK_USED:1%
$ sudo tail -n 6 /var/log/agent-app/monitor-warn.log
[2026-12-13 04:35:02] [WARNING] MEM threshold exceeded (17.5% > 10%)
[2026-12-13 04:36:02] [WARNING] MEM threshold exceeded (15.6% > 10%)
[2026-12-13 04:37:02] [WARNING] MEM threshold exceeded (17.2% > 10%)
[2026-12-13 04:37:30] [WARNING] MEM threshold exceeded (16.7% > 10%)
[2026-12-13 04:37:32] [WARNING] firewall inactive
[2026-12-13 04:37:33] [WARNING] MEM threshold exceeded (16.2% > 10%)
```

## 7. cron

```text
$ sudo service cron start
 * Starting periodic command scheduler cron
   ...done.
$ sudo crontab -u agent-admin -l
* * * * * /home/agent-admin/agent-app/bin/monitor.sh > /dev/null 2>&1
10 0 * * * /home/agent-admin/agent-app/bin/log-retention.sh >> /var/log/agent-app/log-retention.log 2>&1
$ date '+%H:%M:%S'; sudo wc -l /var/log/agent-app/monitor.log
04:37:34
1212 /var/log/agent-app/monitor.log
(2분 10초 기다립니다)
$ sleep 130
$ date '+%H:%M:%S'; sudo wc -l /var/log/agent-app/monitor.log
04:39:44
1214 /var/log/agent-app/monitor.log
```
