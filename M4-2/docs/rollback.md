# 되돌리기 절차 (설정을 바꾸기 전에 작성)

접속이 끊겨도 `docker exec -it -u root codyssey-linux bash`로 다시 들어갈 수 있습니다.

| 바꾸는 것 | 되돌리는 방법 |
| --- | --- |
| SSH 설정 파일 | `sudo cp /etc/ssh/sshd_config.bak /etc/ssh/sshd_config` → `sudo sshd -t` → sshd 다시 시작 |
| 방화벽 | `sudo ufw disable` |
| agent-test의 접근 제어 목록 | `sudo setfacl -x u:agent-test /home/agent-admin/agent-app/upload_files` |
| 애플리케이션 | `sudo pkill -u agent-admin -f agent-app-linux` |
