# 보너스: 방화벽 규칙과 접근 제어 목록을 되돌렸다가 다시 적용

> 아래 출력은 본인이 `student` 계정에서 `sudo`를 써서 실행한 원문입니다(2026-12-13 04:37:27, 컨테이너 시각).

되돌린 대상은 방화벽 허용 규칙 2개와 `agent-test`의 접근 제어 목록입니다. SSH 포트는 되돌리지 않았습니다.

## 1. 되돌리기와 다시 적용 명령 비교

`D=/home/agent-admin/agent-app/upload_files`

| 설정 | 되돌리는 명령 | 다시 적용하는 명령 |
| --- | --- | --- |
| 방화벽 20022/tcp | `sudo ufw delete allow 20022/tcp` | `sudo ufw allow 20022/tcp` |
| 방화벽 15034/tcp | `sudo ufw delete allow 15034/tcp` | `sudo ufw allow 15034/tcp` |
| agent-test 접근 제어 목록 | `sudo setfacl -x u:agent-test $D` | `sudo setfacl -m u:agent-test:r-x $D` |
| agent-test 기본 접근 제어 목록 | `sudo setfacl -d -x u:agent-test $D` | `sudo setfacl -d -m u:agent-test:r-x $D` |

처음 적어 둔 절차([rollback.md](rollback.md))는 방화벽을 통째로 끄는 `ufw disable`이었고 기본 접근 제어 목록을 빠뜨렸습니다. 보너스는 "규칙 두 개"를 되돌리는 것이라 위처럼 규칙만 지우도록 고쳤습니다.

## 2. 되돌리기 전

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

$ sudo -u agent-test touch /home/agent-admin/agent-app/upload_files/from-test.txt
touch: cannot touch '/home/agent-admin/agent-app/upload_files/from-test.txt': Permission denied
```

## 3. 되돌리기 실행

```text
$ sudo ufw delete allow 20022/tcp
Rule deleted
Rule deleted (v6)
$ sudo ufw delete allow 15034/tcp
Rule deleted
Rule deleted (v6)
$ sudo setfacl -x u:agent-test /home/agent-admin/agent-app/upload_files
$ sudo setfacl -d -x u:agent-test /home/agent-admin/agent-app/upload_files
```

## 4. 되돌린 상태 확인

```text
$ sudo ufw status
Status: active
$ sudo getfacl -p /home/agent-admin/agent-app/upload_files
# file: /home/agent-admin/agent-app/upload_files
# owner: agent-admin
# group: agent-common
# flags: -s-
user::rwx
group::rwx
mask::rwx
other::---
default:user::rwx
default:group::rwx
default:mask::rwx
default:other::---

$ sudo -u agent-test touch /home/agent-admin/agent-app/upload_files/bonus-test.txt && echo 'agent-test 쓰기 성공'
agent-test 쓰기 성공
$ sudo rm -f /home/agent-admin/agent-app/upload_files/bonus-test.txt
```

## 5. 다시 적용

```text
$ sudo ufw allow 20022/tcp
Rule added
Rule added (v6)
$ sudo ufw allow 15034/tcp
Rule added
Rule added (v6)
$ sudo setfacl -m u:agent-test:r-x /home/agent-admin/agent-app/upload_files
$ sudo setfacl -d -m u:agent-test:r-x /home/agent-admin/agent-app/upload_files
```

## 6. 다시 적용한 뒤 확인

```text
$ sudo ufw status
Status: active

To                         Action      From
--                         ------      ----
20022/tcp                  ALLOW       Anywhere
15034/tcp                  ALLOW       Anywhere
20022/tcp (v6)             ALLOW       Anywhere (v6)
15034/tcp (v6)             ALLOW       Anywhere (v6)

$ sudo getfacl -p /home/agent-admin/agent-app/upload_files
# file: /home/agent-admin/agent-app/upload_files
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

$ sudo -u agent-test touch /home/agent-admin/agent-app/upload_files/bonus-test.txt
touch: cannot touch '/home/agent-admin/agent-app/upload_files/bonus-test.txt': Permission denied
$ ss -tlnH | grep -E ':(20022|15034) '
LISTEN 0      1      0.0.0.0:15034 0.0.0.0:*
LISTEN 0      128    0.0.0.0:20022 0.0.0.0:*
LISTEN 0      128       [::]:20022    [::]:*
```

## 7. 알게 된 점

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요.

접근 제어 목록을 지우면 `agent-test`의 권한이 줄지 않고 **늘어납니다.** `agent-test`는 폴더의 그룹 `agent-common`에 속해 있어서, 개인 항목이 없어지면 그룹 권한 `rwx`를 받아 쓰기까지 됩니다. 이 항목은 권한을 더하는 것이 아니라 한 계정만 읽기로 **좁히는** 설정이었습니다.
