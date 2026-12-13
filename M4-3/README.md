# 서버 상태 자동 점검

프로세스·포트·방화벽을 점검하고 CPU·메모리·디스크 사용률을 1분마다 기록하는 Bash 스크립트입니다.

## 실행 방법

서버(Ubuntu 22.04)에 배치합니다.

```bash
sudo mkdir -p /home/agent-admin/agent-app/bin
sudo chown agent-dev:agent-core /home/agent-admin/agent-app/bin
sudo chmod 750 /home/agent-admin/agent-app/bin
sudo install -o agent-dev -g agent-core -m 750 bin/monitor.sh /home/agent-admin/agent-app/bin/monitor.sh
```

한 번 실행:

```bash
sudo -u agent-admin /home/agent-admin/agent-app/bin/monitor.sh
```

매분 자동 실행:

```bash
sudo service cron start
echo '* * * * * /home/agent-admin/agent-app/bin/monitor.sh > /dev/null 2>&1' | sudo crontab -u agent-admin -
```

## 결과

| 상황 | 동작 | 종료 코드 |
| --- | --- | --- |
| 정상 | `monitor.log`에 한 줄 추가 | 0 |
| 방화벽 꺼짐, 사용률 초과 | 위에 더해 `monitor-warn.log`에 경고 | 0 |
| 프로세스 없음, 포트 닫힘 | `monitor-warn.log`에만 기록 | 1 |

## 점검 명령을 고른 이유

[수행 내역서](docs/worklog.md)의 "직접 설명"에 적었습니다.

## 보너스

- `bin/report.sh`: 관제 로그의 평균·최대·최소·표본 수
- `bin/log-retention.sh`: 7일 지난 로그 압축, 30일 지난 압축 파일 삭제
- 실행 기록: [docs/bonus.md](docs/bonus.md)

## 발표 자료

- 발표자료: [docs/발표자료.md](docs/발표자료.md)
- 시연 시나리오: [docs/시연시나리오.md](docs/시연시나리오.md)
