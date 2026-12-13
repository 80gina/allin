# 일반 계정(student)에서 다시 확인한 결과

본인이 `student` 계정에서 `sudo`를 써서 실행한 출력 원문입니다(2026-12-13 04:37:27, 컨테이너 시각). 사용한 스크립트는 [직접실행.sh](../../M4-1/직접실행.sh)의 `part42`입니다. 키 파일의 값은 출력하지 않습니다.

## 1. SSH

```text
$ grep -nE '^(Port|PermitRootLogin) ' /etc/ssh/sshd_config
14:Port 20022
33:PermitRootLogin no
$ sudo mkdir -p /run/sshd
$ sudo sshd -t && echo '문법 검사 통과'
문법 검사 통과
$ ss -tlnH | grep -q ':20022 ' || sudo /usr/sbin/sshd
$ ss -tlnH | grep 20022
LISTEN 0      128    0.0.0.0:20022 0.0.0.0:*
LISTEN 0      128       [::]:20022    [::]:*
$ sudo sshd -T | grep -E '^(port|permitrootlogin)'
port 20022
permitrootlogin no
```

## 2. 방화벽

```text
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

## 3. 계정과 그룹

```text
$ id agent-admin
uid=1004(agent-admin) gid=1007(agent-admin) groups=1007(agent-admin),1005(agent-common),1006(agent-core)
$ id agent-dev
uid=1005(agent-dev) gid=1008(agent-dev) groups=1008(agent-dev),1005(agent-common),1006(agent-core)
$ id agent-test
uid=1006(agent-test) gid=1009(agent-test) groups=1009(agent-test),1005(agent-common)
$ id student
uid=1000(student) gid=1000(student) groups=1000(student),27(sudo)
$ sudo -u agent-admin sudo -n ufw status
Status: active

To                         Action      From
--                         ------      ----
20022/tcp                  ALLOW       Anywhere
15034/tcp                  ALLOW       Anywhere
20022/tcp (v6)             ALLOW       Anywhere (v6)
15034/tcp (v6)             ALLOW       Anywhere (v6)
```

## 4. 권한과 접근 제어 목록

```text
$ sudo getfacl /home/agent-admin/agent-app/upload_files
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

$ sudo -u agent-admin touch /home/agent-admin/agent-app/upload_files/from-admin.txt && echo 'agent-admin 쓰기 성공'
agent-admin 쓰기 성공
$ sudo -u agent-dev touch /home/agent-admin/agent-app/upload_files/from-dev.txt && echo 'agent-dev 쓰기 성공'
agent-dev 쓰기 성공
$ sudo -u agent-test ls -l /home/agent-admin/agent-app/upload_files
total 0
-rw-rw----+ 1 agent-admin agent-common 0 Dec 13 04:37 from-admin.txt
-rw-rw----+ 1 agent-dev   agent-common 0 Dec 13 04:37 from-dev.txt
$ sudo -u agent-test cat /home/agent-admin/agent-app/upload_files/from-dev.txt && echo 'agent-test 읽기 성공'
agent-test 읽기 성공
$ sudo -u agent-test touch /home/agent-admin/agent-app/upload_files/from-test.txt
touch: cannot touch '/home/agent-admin/agent-app/upload_files/from-test.txt': Permission denied
$ sudo -u agent-test cat /home/agent-admin/agent-app/api_keys/secret.key
cat: /home/agent-admin/agent-app/api_keys/secret.key: Permission denied
$ sudo -u agent-test ls /var/log/agent-app
ls: cannot open directory '/var/log/agent-app': Permission denied
$ sudo ls -ld /home/agent-admin/agent-app /home/agent-admin/agent-app/upload_files /home/agent-admin/agent-app/api_keys /var/log/agent-app
drwxr-x--x  5 agent-admin agent-core   4096 Dec 10 15:07 /home/agent-admin/agent-app
drwxrws---  2 agent-admin agent-core   4096 Dec 10 15:06 /home/agent-admin/agent-app/api_keys
drwxrws---+ 2 agent-admin agent-common 4096 Dec 12 12:54 /home/agent-admin/agent-app/upload_files
drwxrws---  2 agent-admin agent-core   4096 Dec 12 14:20 /var/log/agent-app
```

## 5. 환경 변수와 키 파일 (값은 출력하지 않는다)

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
$ sudo ls -l /home/agent-admin/agent-app/api_keys/secret.key
-rw-r----- 1 agent-admin agent-core 19 Dec 10 15:06 /home/agent-admin/agent-app/api_keys/secret.key
```

## 7. 실행 중인 앱

```text
$ ps -u agent-admin -o pid,ppid,user,cmd
    PID    PPID USER     CMD
   4990    4988 agent-a+ /home/agent-admin/agent-app/agent-app-linux-arm64
   4992    4990 agent-a+ /home/agent-admin/agent-app/agent-app-linux-arm64
$ ss -tlnH | grep 15034
LISTEN 0      1      0.0.0.0:15034 0.0.0.0:*
```
