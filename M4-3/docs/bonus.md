# 보너스: 요약 리포트와 로그 보존 정책

> 2번의 전체 요약과 3번은 본인이 `student` 계정에서 실행한 출력입니다(2026-12-13 04:37:29, 컨테이너 시각). 1번 배치, 2번의 구간 지정, 4·5번은 AI(Claude)가 `docker exec -u root`로 들어간 셸에서 실행한 기록입니다.

## 1. 배치

```text
$ sudo install -o agent-dev -g agent-core -m 750 /tmp/report.sh /tmp/log-retention.sh /home/agent-admin/agent-app/bin/
$ ls -l /home/agent-admin/agent-app/bin
total 16
-rwxr-x--- 1 agent-dev agent-core 1678 Dec 12 12:55 log-retention.sh
-rwxr-x--- 1 agent-dev agent-core 5054 Dec 10 15:07 monitor.sh
-rwxr-x--- 1 agent-dev agent-core 1786 Dec 12 12:55 report.sh
```

## 2. 요약 리포트 (`bin/report.sh`)

`monitor.log`와 교체된 로그를 모두 읽어 CPU·메모리·디스크의 평균, 최대, 최소, 표본 수를 한 화면에 보여 줍니다. 시작·종료 시각을 주면 그 구간만 계산합니다.

```text
$ sudo -u agent-admin /home/agent-admin/agent-app/bin/report.sh
====== MONITOR REPORT ======
구간   : 2026-12-10 15:07:46 ~ 2026-12-13 04:39:02
표본 수: 1214
항목      평균     최대     최소
CPU        3.1%    99.7%     0.2%
MEM       16.8%    27.8%    13.1%
DISK       1.0%     1.0%     1.0%
$ sudo -u agent-admin /home/agent-admin/agent-app/bin/report.sh '2026-12-10 15:07:00' '2026-12-10 15:12:00'
====== MONITOR REPORT ======
구간   : 2026-12-10 15:07:46 ~ 2026-12-10 15:11:02
표본 수: 7
항목      평균     최대     최소
CPU       15.8%    99.7%     0.7%
MEM       14.0%    14.4%    13.4%
DISK       1.0%     1.0%     1.0%
$ sudo -u agent-admin /home/agent-admin/agent-app/bin/report.sh '2020-01-01 00:00:00' '2020-01-02 00:00:00'; echo "종료 코드 $?"
[ERROR] 해당 구간에 기록이 없습니다.
종료 코드 1
```

## 3. 보존 정책 (`bin/log-retention.sh`)

| 대상 | 조건 | 동작 |
| --- | --- | --- |
| 교체된 로그 `monitor.log.N`, `monitor-warn.log.N` | 마지막 기록이 7일 지남 | 압축해 `archive/`로 이동 |
| `archive/*.gz` | 마지막 기록이 30일 지남 | 삭제 |
| 지금 쓰는 `monitor.log`, `monitor-warn.log` | 해당 없음 | 건드리지 않음 |

압축 파일은 원본의 수정 시각을 그대로 가지므로 30일은 마지막 기록 시각부터 셉니다. 교체 번호는 다시 쓰이기 때문에 파일 이름에 시각을 붙여 덮어쓰기를 막았습니다.

시험은 실제 로그를 건드리지 않도록 임시 디렉토리에서 날짜를 과거로 바꿔 했습니다.

```text
$ sudo -u agent-admin mkdir -p /tmp/retention-test/archive
$ sudo -u agent-admin bash -c 'cd /tmp/retention-test; echo now > monitor.log; echo old > monitor.log.2; echo z > archive/monitor.log.9.old.gz'
$ sudo -u agent-admin touch -d '8 days ago' /tmp/retention-test/monitor.log.2
$ sudo -u agent-admin touch -d '31 days ago' /tmp/retention-test/archive/monitor.log.9.old.gz
$ sudo -u agent-admin env MONITOR_LOG_DIR=/tmp/retention-test /home/agent-admin/agent-app/bin/log-retention.sh
[INFO] 압축: monitor.log.2 -> archive/monitor.log.2.20261205043944.gz
[INFO] 삭제: archive/monitor.log.9.old.gz
[DONE] 압축 1개, 삭제 1개
$ sudo ls -l /tmp/retention-test /tmp/retention-test/archive
/tmp/retention-test:
total 8
drwxrwxr-x 2 agent-admin agent-admin 4096 Dec 13 04:39 archive
-rw-rw-r-- 1 agent-admin agent-admin    4 Dec 13 04:39 monitor.log

/tmp/retention-test/archive:
total 4
-rw-rw-r-- 1 agent-admin agent-admin 38 Dec  5 04:39 monitor.log.2.20261205043944.gz
$ sudo rm -rf /tmp/retention-test
```

## 4. 예외 처리 (대상 0개, 디렉토리 없음, 권한 부족)

```text
$ sudo -u agent-admin env MONITOR_LOG_DIR=/tmp/retention-test /home/agent-admin/agent-app/bin/log-retention.sh; echo "종료 코드 $?"
[DONE] 압축 0개, 삭제 0개
종료 코드 0
$ sudo -u agent-admin env MONITOR_LOG_DIR=/tmp/retention-test/none /home/agent-admin/agent-app/bin/log-retention.sh; echo "종료 코드 $?"
[ERROR] 로그 디렉토리가 없습니다: /tmp/retention-test/none
종료 코드 1
$ sudo chmod 500 /tmp/retention-test
$ sudo -u agent-admin env MONITOR_LOG_DIR=/tmp/retention-test /home/agent-admin/agent-app/bin/log-retention.sh; echo "종료 코드 $?"
[ERROR] 로그 디렉토리 권한이 부족합니다: /tmp/retention-test
종료 코드 1
$ sudo chmod 700 /tmp/retention-test
$ sudo rm -rf /tmp/retention-test
```

## 5. 매일 실행 등록

```text
$ (sudo crontab -u agent-admin -l | grep -v log-retention; echo '10 0 * * * /home/agent-admin/agent-app/bin/log-retention.sh >> /var/log/agent-app/log-retention.log 2>&1') | sudo crontab -u agent-admin -
$ sudo crontab -u agent-admin -l
* * * * * /home/agent-admin/agent-app/bin/monitor.sh > /dev/null 2>&1
10 0 * * * /home/agent-admin/agent-app/bin/log-retention.sh >> /var/log/agent-app/log-retention.log 2>&1
```

## 6. 용량 기준과 시간 기준

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요.

10MB·10개 교체는 디스크가 갑자기 차는 것을 막고, 7일·30일 정책은 오래된 기록을 정리합니다. 로그가 적은 서버는 10MB에 닿지 않아 교체 파일이 생기지 않으므로, 이 때는 보존 정책이 할 일이 없습니다.
