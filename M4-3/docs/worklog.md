# 수행 내역서: 컴퓨터가 알아서 자기 상태를 점검하게 만들기

> 아래 출력은 AI(Claude)가 `docker exec -u root`로 들어간 셸에서 실행한 첫 기록입니다.
> 배치, 정상 상태, 방화벽 비활성, 로그 누적, cron은 본인이 일반 계정 `student`에서 다시 실행했습니다: [student-run.md](student-run.md)

실습 서버: Docker 컨테이너 `codyssey-linux` (Ubuntu 22.04.5, aarch64).
앞 과제(문단속)에서 만든 계정·권한·앱을 그대로 썼기 때문에 `setup.sh`는 실행하지 않았고, `cron` 패키지만 추가했다.

## 1. 스크립트 배치와 권한

```text
$ sudo mkdir -p /home/agent-admin/agent-app/bin && sudo chown agent-dev:agent-core /home/agent-admin/agent-app/bin && sudo chmod 750 /home/agent-admin/agent-app/bin
$ sudo install -o agent-dev -g agent-core -m 750 /tmp/m43/monitor.sh /home/agent-admin/agent-app/bin/monitor.sh
$ ls -l /home/agent-admin/agent-app/bin/monitor.sh
-rwxr-x--- 1 agent-dev agent-core 5054 Dec 10 15:07 /home/agent-admin/agent-app/bin/monitor.sh
$ sudo -u agent-admin /home/agent-admin/agent-app/bin/monitor.sh > /dev/null; echo "종료 코드 $?"
종료 코드 0
$ sudo -u agent-test bash -c /home/agent-admin/agent-app/bin/monitor.sh; echo "종료 코드 $?"
bash: line 1: /home/agent-admin/agent-app/bin/monitor.sh: Permission denied
종료 코드 126
```

## 2. 정상 상태

```text
$ sudo -u agent-admin /home/agent-admin/agent-app/bin/monitor.sh; echo "종료 코드 $?"
====== SYSTEM MONITOR RESULT ======
[HEALTH CHECK]
Checking process ... [OK] (PID: 4804)
Checking port 15034 ... [OK]
[STATUS CHECK]
Checking firewall ... [OK]
[RESOURCE MONITORING]
CPU Usage : 1.4%
MEM Usage : 14.1%
DISK Used : 1%
[WARNING] MEM threshold exceeded (14.1% > 10%)
[INFO] Log appended: /var/log/agent-app/monitor.log
종료 코드 0
```

## 3. 애플리케이션 종료 상태 (실패: 종료 코드 1, 일반 로그는 늘지 않음)

```text
$ sudo wc -l /var/log/agent-app/monitor.log
2 /var/log/agent-app/monitor.log
$ sudo pkill -u agent-admin -f agent-app-linux
$ sudo -u agent-admin /home/agent-admin/agent-app/bin/monitor.sh; echo "종료 코드 $?"
====== SYSTEM MONITOR RESULT ======
[HEALTH CHECK]
Checking process ... [FAIL]
[WARNING] process not found: agent-app
종료 코드 1
$ sudo wc -l /var/log/agent-app/monitor.log
2 /var/log/agent-app/monitor.log
$ sudo tail -n 1 /var/log/agent-app/monitor-warn.log
[2026-12-10 15:07:50] [WARNING] process not found: agent-app
(복구: 앱 다시 실행)
$ ss -tlnH | grep 15034
LISTEN 0      1      0.0.0.0:15034 0.0.0.0:*
```

## 4. 방화벽 비활성 상태 (경고만 남기고 종료 코드 0)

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
CPU Usage : 1.2%
MEM Usage : 13.4%
DISK Used : 1%
[WARNING] MEM threshold exceeded (13.4% > 10%)
[INFO] Log appended: /var/log/agent-app/monitor.log
종료 코드 0
$ sudo ufw --force enable
Firewall is active and enabled on system startup
$ sudo ufw status | head -n 1
Status: active
```

## 5. CPU 부하 상태

```text
$ nproc
12
$ for i in $(seq $(nproc)); do timeout 15 yes > /dev/null & done
$ sudo -u agent-admin /home/agent-admin/agent-app/bin/monitor.sh; echo "종료 코드 $?"
====== SYSTEM MONITOR RESULT ======
[HEALTH CHECK]
Checking process ... [OK] (PID: 4990)
Checking port 15034 ... [OK]
[STATUS CHECK]
Checking firewall ... [OK]
[RESOURCE MONITORING]
CPU Usage : 99.7%
MEM Usage : 13.6%
DISK Used : 1%
[WARNING] CPU threshold exceeded (99.7% > 20%)
[WARNING] MEM threshold exceeded (13.6% > 10%)
[INFO] Log appended: /var/log/agent-app/monitor.log
종료 코드 0
$ pgrep -x yes || echo '부하 프로세스 모두 종료됨'
부하 프로세스 모두 종료됨
```

## 6. 로그 누적

```text
$ sudo tail -n 4 /var/log/agent-app/monitor.log
[2026-12-10 15:07:46] PID:4804 CPU:0.7% MEM:14.4% DISK_USED:1%
[2026-12-10 15:07:47] PID:4804 CPU:1.4% MEM:14.1% DISK_USED:1%
[2026-12-10 15:07:59] PID:4990 CPU:1.2% MEM:13.4% DISK_USED:1%
[2026-12-10 15:08:03] PID:4990 CPU:99.7% MEM:13.6% DISK_USED:1%
$ sudo tail -n 6 /var/log/agent-app/monitor-warn.log
[2026-12-10 15:07:47] [WARNING] MEM threshold exceeded (14.1% > 10%)
[2026-12-10 15:07:50] [WARNING] process not found: agent-app
[2026-12-10 15:07:58] [WARNING] firewall inactive
[2026-12-10 15:07:59] [WARNING] MEM threshold exceeded (13.4% > 10%)
[2026-12-10 15:08:03] [WARNING] CPU threshold exceeded (99.7% > 20%)
[2026-12-10 15:08:03] [WARNING] MEM threshold exceeded (13.6% > 10%)
```

## 7. cron 자동 실행

컨테이너에는 cron 실행 기록(syslog)이 없어 로그 줄 수가 늘어나는 것으로 확인했다.

```text
$ sudo service cron start
 * Starting periodic command scheduler cron
   ...done.
$ echo '* * * * * /home/agent-admin/agent-app/bin/monitor.sh > /dev/null 2>&1' | sudo crontab -u agent-admin -
$ sudo crontab -u agent-admin -l
* * * * * /home/agent-admin/agent-app/bin/monitor.sh > /dev/null 2>&1
$ date '+%H:%M:%S'; sudo wc -l /var/log/agent-app/monitor.log
15:08:15
4 /var/log/agent-app/monitor.log
$ sleep 130
$ date '+%H:%M:%S'; sudo wc -l /var/log/agent-app/monitor.log
15:10:25
6 /var/log/agent-app/monitor.log
$ sudo tail -n 3 /var/log/agent-app/monitor.log
[2026-12-10 15:08:03] PID:4990 CPU:99.7% MEM:13.6% DISK_USED:1%
[2026-12-10 15:09:03] PID:4990 CPU:2.7% MEM:14.4% DISK_USED:1%
[2026-12-10 15:10:02] PID:4990 CPU:2.5% MEM:14.1% DISK_USED:1%
```

## 8. 로그 용량 관리

방식: 스크립트의 `rotate_log` 함수가 기록하기 전에 크기를 확인한다. 10MB에 가까우면 `monitor.log` → `monitor.log.1` → … → `monitor.log.9`로 번호를 밀고, 10번째를 넘는 가장 오래된 파일은 지운다.
시험은 실제 로그를 건드리지 않도록 임시 디렉토리에서 했다.

```text
$ sudo -u agent-admin mkdir -p /tmp/rotate-test
$ (로그를 10MB로 키우고 실행하기를 12번 반복)
$ ls -l /tmp/rotate-test/ | grep -v warn
total 44
-rw-rw-r-- 1 agent-admin agent-admin       63 Dec 10 15:10 monitor.log
-rw-rw-r-- 1 agent-admin agent-admin 10485760 Dec 10 15:10 monitor.log.1
-rw-rw-r-- 1 agent-admin agent-admin 10485760 Dec 10 15:10 monitor.log.2
-rw-rw-r-- 1 agent-admin agent-admin 10485760 Dec 10 15:10 monitor.log.3
-rw-rw-r-- 1 agent-admin agent-admin 10485760 Dec 10 15:10 monitor.log.4
-rw-rw-r-- 1 agent-admin agent-admin 10485760 Dec 10 15:10 monitor.log.5
-rw-rw-r-- 1 agent-admin agent-admin 10485760 Dec 10 15:10 monitor.log.6
-rw-rw-r-- 1 agent-admin agent-admin 10485760 Dec 10 15:10 monitor.log.7
-rw-rw-r-- 1 agent-admin agent-admin 10485760 Dec 10 15:10 monitor.log.8
-rw-rw-r-- 1 agent-admin agent-admin 10485760 Dec 10 15:10 monitor.log.9
$ ls /tmp/rotate-test/monitor.log* | wc -l
10
$ sudo rm -rf /tmp/rotate-test
```

## 직접 설명

> ✏️ 아래는 초안입니다. 본인 말로 고쳐 쓰세요.

**프로세스와 포트 확인 명령을 고른 이유**
- `pgrep -f`: 앱 이름이 15자를 넘어서 이름만 비교하면 찾지 못합니다. `-f`는 전체 명령줄을 비교합니다. `ps | grep`과 달리 검색하는 명령 자신이 잡히지 않습니다.
- `ss -tlnH`: 실제로 연결을 기다리는(리슨) 포트 목록을 바로 보여 줍니다.

**방화벽 상태를 `sudo -n ufw status`로 읽은 이유**
설정 파일(`/etc/ufw/ufw.conf`)은 설정값일 뿐이지만 이 명령은 지금 상태를 알려 줍니다. 앞 과제에서 이 명령 하나만 암호 없이 쓸 수 있게 허용해 두었습니다.

**실패와 경고를 나눈 기준**
프로세스나 포트가 없으면 서비스를 지금 쓸 수 없으므로 실패(종료 코드 1)로 끝냅니다. 방화벽 꺼짐과 사용률 초과는 서비스는 되지만 곧 문제가 될 수 있는 신호라서 경고만 남깁니다.

**세 임계값의 뜻**
- CPU 20%: 계산 장치가 평소보다 바쁘다는 신호입니다. 응답이 느려질 수 있습니다.
- 메모리 10%: 사용 중인 메모리 비율입니다. 계속 늘면 프로그램이 강제 종료될 수 있습니다. 이 값은 낮아서 평소에도 경고가 납니다.
- 디스크 80%: 저장 공간이 얼마 남지 않았다는 신호입니다. 가득 차면 로그도 쓸 수 없습니다.

**로그 용량 관리 방식을 고른 이유**
스크립트 안에 두면 별도 도구의 설정과 권한이 필요 없고, cron이 실행할 때마다 함께 확인됩니다.
