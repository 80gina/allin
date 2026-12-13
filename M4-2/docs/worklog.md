# 수행 내역서: 내 서버에 아무나 못 들어오게 문단속하기

> 설정 명령(설치, 계정 생성, 권한 설정)과 아래 첫 실행 출력은 AI(Claude)가 `docker exec -u root`로 들어간 셸에서 실행한 기록입니다.
> 설정 결과는 본인이 일반 계정 `student`에서 `sudo`로 다시 확인했습니다: [student-run.md](student-run.md)

실습 서버: Docker 컨테이너 `codyssey-linux` (Ubuntu 22.04.5, aarch64)
설치한 패키지: openssh-server, ufw, acl, iproute2 (sudo, procps는 이미 있었음)

## 작업 순서

1. 되돌리기 절차 작성
2. 방화벽 허용 규칙 2개 추가 후 방화벽 켜기
3. SSH 포트 20022 변경, root 원격 로그인 차단
4. 계정 3개와 그룹 2개, sudoers 규칙
5. 디렉토리 권한과 접근 제어 목록
6. 환경 변수와 키 파일
7. 애플리케이션 실행

## 되돌리기 절차 (설정을 바꾸기 전에 작성)

접속이 끊겨도 `docker exec -it -u root codyssey-linux bash`로 다시 들어갈 수 있다.

| 바꾸는 것 | 되돌리는 방법 |
| --- | --- |
| SSH 설정 파일 | `sudo cp /etc/ssh/sshd_config.bak /etc/ssh/sshd_config` → `sudo sshd -t` → sshd 다시 시작 |
| 방화벽 | `sudo ufw disable` |
| agent-test의 접근 제어 목록 | `sudo setfacl -x u:agent-test /home/agent-admin/agent-app/upload_files` |
| 애플리케이션 | `sudo pkill -u agent-admin -f agent-app-linux` |

## 1. SSH 접속 보안

```text
$ sudo cp -n /etc/ssh/sshd_config /etc/ssh/sshd_config.bak
$ sudo sed -i 's/^#\?Port .*/Port 20022/; s/^#\?PermitRootLogin .*/PermitRootLogin no/' /etc/ssh/sshd_config
$ grep -nE '^(Port|PermitRootLogin) ' /etc/ssh/sshd_config
14:Port 20022
33:PermitRootLogin no
$ sudo mkdir -p /run/sshd
$ sudo sshd -t && echo '문법 검사 통과'
문법 검사 통과
$ sudo /usr/sbin/sshd
$ ss -tlnH | grep 20022
LISTEN 0      128    0.0.0.0:20022 0.0.0.0:*
LISTEN 0      128       [::]:20022    [::]:*
$ sudo sshd -T | grep -E '^(port|permitrootlogin)'
port 20022
permitrootlogin no
```

## 2. 방화벽

```text
$ sudo ufw allow 20022/tcp
Rules updated
Rules updated (v6)
$ sudo ufw allow 15034/tcp
Rules updated
Rules updated (v6)
$ sudo ufw --force enable
Firewall is active and enabled on system startup
$ sudo ufw status verbose
Status: active
Logging: on (low)
Default: deny (incoming), allow (outgoing), deny (routed)
New profiles: skip

To                         Action      From
--                         ------      ----
20022/tcp                  ALLOW IN    Anywhere                  
15034/tcp                  ALLOW IN    Anywhere                  
20022/tcp (v6)             ALLOW IN    Anywhere (v6)             
15034/tcp (v6)             ALLOW IN    Anywhere (v6)
```

## 3. 계정, 그룹, sudoers

```text
$ sudo groupadd agent-common
$ sudo groupadd agent-core
$ sudo useradd -m -s /bin/bash agent-admin
$ sudo useradd -m -s /bin/bash agent-dev
$ sudo useradd -m -s /bin/bash agent-test
$ sudo usermod -aG agent-common,agent-core agent-admin
$ sudo usermod -aG agent-common,agent-core agent-dev
$ sudo usermod -aG agent-common agent-test
$ id agent-admin
uid=1004(agent-admin) gid=1007(agent-admin) groups=1007(agent-admin),1005(agent-common),1006(agent-core)
$ id agent-dev
uid=1005(agent-dev) gid=1008(agent-dev) groups=1008(agent-dev),1005(agent-common),1006(agent-core)
$ id agent-test
uid=1006(agent-test) gid=1009(agent-test) groups=1009(agent-test),1005(agent-common)
$ id student
uid=1000(student) gid=1000(student) groups=1000(student),27(sudo)
```

```text
$ echo 'agent-admin ALL=(root) NOPASSWD: /usr/sbin/ufw status' | sudo tee /etc/sudoers.d/agent-admin
agent-admin ALL=(root) NOPASSWD: /usr/sbin/ufw status
$ sudo chmod 440 /etc/sudoers.d/agent-admin
$ sudo visudo -cf /etc/sudoers.d/agent-admin
/etc/sudoers.d/agent-admin: parsed OK
$ sudo -u agent-admin sudo -n ufw status
Status: active

To                         Action      From
--                         ------      ----
20022/tcp                  ALLOW       Anywhere                  
15034/tcp                  ALLOW       Anywhere                  
20022/tcp (v6)             ALLOW       Anywhere (v6)             
15034/tcp (v6)             ALLOW       Anywhere (v6)
```

## 4. 디렉토리 권한과 접근 제어 목록

```text
$ sudo chmod 751 /home/agent-admin
$ sudo mkdir -p /home/agent-admin/agent-app/upload_files /home/agent-admin/agent-app/api_keys /var/log/agent-app
$ sudo chown agent-admin:agent-core /home/agent-admin/agent-app && sudo chmod 751 /home/agent-admin/agent-app
$ sudo chown agent-admin:agent-common /home/agent-admin/agent-app/upload_files && sudo chmod 2770 /home/agent-admin/agent-app/upload_files
$ sudo chown agent-admin:agent-core /home/agent-admin/agent-app/api_keys /var/log/agent-app && sudo chmod 2770 /home/agent-admin/agent-app/api_keys /var/log/agent-app
$ sudo setfacl -m u:agent-test:r-x /home/agent-admin/agent-app/upload_files
$ sudo setfacl -d -m u:agent-test:r-x /home/agent-admin/agent-app/upload_files
$ getfacl /home/agent-admin/agent-app/upload_files
getfacl: Removing leading '/' from absolute path names
# file: home/agent-admin/agent-app/upload_files
# owner: agent-admin
# group: agent-common
# flags: -s-
user::rwx
user:agent-test:r-x
group::rwx
mask::rwx
other::---
default:user::rwx
default:user:agent-test:r-x
default:group::rwx
default:mask::rwx
default:other::---
```

### 접근 허용과 거부 확인

```text
$ sudo -u agent-admin touch /home/agent-admin/agent-app/upload_files/from-admin.txt && echo 'agent-admin 쓰기 성공'
agent-admin 쓰기 성공
$ sudo -u agent-dev touch /home/agent-admin/agent-app/upload_files/from-dev.txt && echo 'agent-dev 쓰기 성공'
agent-dev 쓰기 성공
$ sudo -u agent-test ls -l /home/agent-admin/agent-app/upload_files
total 0
-rw-rw----+ 1 agent-admin agent-common 0 Dec 10 15:06 from-admin.txt
-rw-rw----+ 1 agent-dev   agent-common 0 Dec 10 15:06 from-dev.txt
$ sudo -u agent-test cat /home/agent-admin/agent-app/upload_files/from-dev.txt && echo 'agent-test 읽기 성공'
agent-test 읽기 성공
$ sudo -u agent-test touch /home/agent-admin/agent-app/upload_files/from-test.txt
touch: cannot touch '/home/agent-admin/agent-app/upload_files/from-test.txt': Permission denied
$ sudo -u agent-test cat /home/agent-admin/agent-app/api_keys/secret.key
cat: /home/agent-admin/agent-app/api_keys/secret.key: Permission denied
$ sudo -u agent-test ls /var/log/agent-app
ls: cannot open directory '/var/log/agent-app': Permission denied
$ ls -ld /home/agent-admin/agent-app /home/agent-admin/agent-app/upload_files /home/agent-admin/agent-app/api_keys /var/log/agent-app
drwxr-x--x  4 agent-admin agent-core   4096 Dec 10 15:06 /home/agent-admin/agent-app
drwxrws---  2 agent-admin agent-core   4096 Dec 10 15:06 /home/agent-admin/agent-app/api_keys
drwxrws---+ 2 agent-admin agent-common 4096 Dec 10 15:06 /home/agent-admin/agent-app/upload_files
drwxrws---  2 agent-admin agent-core   4096 Dec 10 15:06 /var/log/agent-app
```

## 5. 환경 변수와 키 파일

```text
$ cat /etc/profile.d/agent-env.sh
export AGENT_HOME=/home/agent-admin/agent-app
export AGENT_PORT=15034
export AGENT_UPLOAD_DIR=/home/agent-admin/agent-app/upload_files
export AGENT_KEY_PATH=/home/agent-admin/agent-app/api_keys
$ sudo -u agent-admin bash -lc 'env | grep ^AGENT_ | sort'
AGENT_HOME=/home/agent-admin/agent-app
AGENT_KEY_PATH=/home/agent-admin/agent-app/api_keys
AGENT_PORT=15034
AGENT_UPLOAD_DIR=/home/agent-admin/agent-app/upload_files
```

키 파일은 `$AGENT_KEY_PATH/secret.key`에 시험 값 한 줄로 만들었다. 값은 이 문서에 적지 않는다.

```text
$ ls -l /home/agent-admin/agent-app/api_keys/secret.key
-rw-r----- 1 agent-admin agent-core 19 Dec 10 15:06 /home/agent-admin/agent-app/api_keys/secret.key
$ wc -l /home/agent-admin/agent-app/api_keys/secret.key
1 /home/agent-admin/agent-app/api_keys/secret.key
```

## 6. 애플리케이션 실행 점검

```text
$ sudo install -o agent-admin -g agent-core -m 750 /tmp/m42/agent-app-linux-arm64 /home/agent-admin/agent-app/agent-app-linux-arm64
$ ls -l /home/agent-admin/agent-app/agent-app-linux-arm64
-rwxr-x--- 1 agent-admin agent-core 7537848 Dec 10 15:06 /home/agent-admin/agent-app/agent-app-linux-arm64
```

실행 명령 (agent-admin 계정, 로그인 셸에서 환경 변수를 읽음):

```bash
sudo -u agent-admin bash -lc 'exec $AGENT_HOME/agent-app-linux-arm64' > /tmp/agent-app.log 2>&1 &
```

실행 로그, 프로세스 2개, 포트 리슨 확인 (`cat /tmp/agent-app.log`, `ps -u agent-admin -o pid,ppid,user,cmd`, `ss -tlnH | grep 15034`):

```text
>>> Starting Agent Boot Sequence...
[1/5] Checking User Account               [OK]
   ... Running as service user 'agent-admin' (uid=1004)
[2/5] Verifying Environment Variables     [OK]
   ... All required Envs correct
[3/5] Checking Required Files             [OK]
   ... Verified 'secret.key' with correct key string.
[4/5] Checking Port Availability          [OK]
   ... Port 15034 is available.
[5/5] Verifying Log Permission            [OK]
   ... Log directory is writable: /var/log/agent-app
------------------------------------------------------------
All Boot Checks Passed!
Agent READY
2026-12-10 15:06:20,308 [INFO] [SafetyGuard] Process priority lowered (nice=10).
2026-12-10 15:06:20,308 [INFO] Agent listening at port 15034
2026-12-10 15:06:20,308 [INFO] === Agent Worker Started ===
2026-12-10 15:06:20,309 [INFO]    > Cycle: 0 -> 256MB/Lv10 -> 0
2026-12-10 15:06:20,309 [INFO] --- Step Info: Mode=UP, CPU Lv=1, Mem=0MB ---
2026-12-10 15:06:20,323 [INFO] [Memory] Increasing... (+25 MB) Total: 25 MB
2026-12-10 15:06:20,323 [INFO] [CPU] Occupy core for 1s (Level 1)
2026-12-10 15:06:22,324 [INFO] --- Step Info: Mode=UP, CPU Lv=2, Mem=25MB ---
2026-12-10 15:06:22,346 [INFO] [Memory] Increasing... (+25 MB) Total: 50 MB
2026-12-10 15:06:22,346 [INFO] [CPU] Occupy core for 2s (Level 2)
2026-12-10 15:06:25,347 [INFO] --- Step Info: Mode=UP, CPU Lv=3, Mem=50MB ---
2026-12-10 15:06:25,385 [INFO] [Memory] Increasing... (+25 MB) Total: 75 MB
$ ps -u agent-admin -o pid,ppid,user,cmd
    PID    PPID USER     CMD
   4804    4797 agent-a+ /home/agent-admin/agent-app/agent-app-linux-arm64
   4806    4804 agent-a+ /home/agent-admin/agent-app/agent-app-linux-arm64
$ ss -tlnH | grep 15034
LISTEN 0      1      0.0.0.0:15034 0.0.0.0:*
```

## 체크리스트

| 항목 | 확인 명령어 | 결과 |
| --- | --- | --- |
| SSH 포트 20022 설정과 리슨 | `sudo sshd -T`, `ss -tlnH` | 통과: `port 20022`, `0.0.0.0:20022` LISTEN |
| root 원격 로그인 차단 | `sudo sshd -T` | 통과: `permitrootlogin no` |
| 방화벽 활성, 허용 포트 2개 | `sudo ufw status verbose` | 통과: active, 20022·15034만 허용 |
| 계정 3개, 그룹 2개, agent-admin이 agent-core | `id` | 통과 |
| upload_files 접근 허용 | `sudo -u agent-dev touch` | 통과: admin·dev 쓰기, test 읽기만 |
| 핵심 그룹이 아닌 계정 거부 | `sudo -u agent-test cat`, `ls` | 통과: 키 파일과 로그 디렉토리 모두 Permission denied |
| upload_files 접근 제어 목록 | `getfacl` | 통과: `user:agent-test:r-x`, 기본 ACL 포함 |
| 키 파일·로그 디렉토리가 agent-core로 제한 | `ls -l`, `ls -ld` | 통과 |
| 애플리케이션 점검 5단계, READY, 포트 15034 | 실행 로그, `ss -tlnH` | 통과 |

## 직접 설명

> ✏️ 아래 세 가지는 초안입니다. 본인 말로 고쳐 쓰세요.

**방화벽 도구로 UFW를 고른 이유**
명령이 짧아 어떤 포트를 열었는지 한눈에 보이고, 컨테이너 환경에서도 규칙이 적용됩니다. firewalld는 컨테이너의 기본 설정에서는 잘 동작하지 않습니다.

**경로를 절대 경로로 적은 이유**
상대 경로는 어느 폴더에서 실행하느냐에 따라 다른 곳을 가리킵니다. 절대 경로는 누가 어디에서 실행해도 같은 파일을 가리킵니다.

**키 값을 기록에서 뺀 이유**
문서는 저장소에 올라가 여러 사람이 볼 수 있습니다. 값 대신 경로만 적으면 권한이 있는 사람만 서버에서 값을 읽을 수 있습니다.
