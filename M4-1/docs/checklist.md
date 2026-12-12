# 계정과 권한 점검 체크리스트

실행 환경: Docker 컨테이너 `ubuntu:22.04`, 일반 계정 `student`

> ✏️ **제출 전에 지울 안내:** 4번(삭제 실험)은 본인이 직접 실행한 출력입니다. 2, 5, 6번 출력은 AI가 이 컨테이너에서 실행해 얻은 것이니, `실습순서.md`를 따라 직접 다시 실행해 본인 출력으로 바꾸세요. ✏️ 표시한 설명은 초안이니 본인 말로 고치세요.

## 1. 점검 표

| 항목 | 확인 명령어 | 결과 |
| --- | --- | --- |
| devuser의 그룹 소속 | `id devuser` | devteam에 속함 |
| guestuser의 그룹 소속 | `id guestuser` | devteam에 속하지 않음 |
| 계정 전환 확인 | `whoami` (devuser로 실행) | `devuser` |
| 읽기 전용 파일 삭제 | `rm -f readonly.txt` | 폴더 쓰기 가능하면 삭제됨, 불가하면 `Permission denied` |
| 공유 폴더 권한 | `ls -ld /srv/practice/shared` | `drwxrwx--- student devteam` (770) |
| 팀원의 읽기·쓰기 | `touch`, `echo >`, `cat` (devuser) | 성공 |
| 팀원이 아닌 계정의 접근 | `ls`, `touch` (guestuser) | `Permission denied` |
| 프로세스 실행 계정 | `ps -eo user:20,pid,args \| grep "sleep 300"` | `student`와 `root`로 나뉨 |
| 남의 프로세스 종료 | `kill 654` (student) | `Operation not permitted` |

## 2. 사용자와 그룹 (출력 원문)

```text
student@8a7eb27d1918:/srv/practice$ whoami
student
student@8a7eb27d1918:/srv/practice$ id devuser
uid=1002(devuser) gid=1003(devuser) groups=1003(devuser),1001(devteam)
student@8a7eb27d1918:/srv/practice$ id guestuser
uid=1003(guestuser) gid=1004(guestuser) groups=1004(guestuser)
devuser@8a7eb27d1918:/srv/practice$ whoami
devuser
```

## 3. 파일과 디렉터리의 rwx

| 대상 | r로 할 수 있던 것 | w로 할 수 있던 것 | x로 할 수 있던 것 | 숫자 표기 |
| --- | --- | --- | --- | --- |
| 파일 | 내용 읽기 (`cat`) | 내용 고치기 (`echo >`) | 프로그램으로 실행 (`./run.sh`) | 444, 644, 744 |
| 디렉터리 | 목록 보기 (`ls`) | 안에 파일 만들기·지우기 | 안으로 들어가기 (`cd`) | 555, 755, 770 |

## 4. 읽기 전용 파일 삭제 실험

| 시도 | 결과 |
| --- | --- |
| 읽기 전용 파일을 만들고 삭제 | 삭제됨 (`No such file or directory`) |
| 같은 파일을 다시 만들고, 디렉터리의 쓰기 권한을 뺀 뒤 삭제 | 삭제 거부, 파일이 남아 있음 (`Permission denied`) |

첫 번째 시도:

```text
student@8a7eb27d1918:/$ cd /srv/practice
student@8a7eb27d1918:/srv/practice$ echo hello > readonly.txt
student@8a7eb27d1918:/srv/practice$ chmod 444 readonly.txt
student@8a7eb27d1918:/srv/practice$ ls -l readonly.txt
-r--r--r-- 1 student student 6 Dec 10 14:49 readonly.txt
student@8a7eb27d1918:/srv/practice$ rm -f readonly.txt
student@8a7eb27d1918:/srv/practice$ ls -l readonly.txt
ls: cannot access 'readonly.txt': No such file or directory
```

두 번째 시도:

```text
student@8a7eb27d1918:/srv/practice$ echo hello > readonly.txt
student@8a7eb27d1918:/srv/practice$ chmod 444 readonly.txt
student@8a7eb27d1918:/srv/practice$ chmod u-w /srv/practice
student@8a7eb27d1918:/srv/practice$ ls -ld /srv/practice
dr-xr-xr-x 2 student student 4096 Dec 10 14:50 /srv/practice
student@8a7eb27d1918:/srv/practice$ rm -f readonly.txt
rm: cannot remove 'readonly.txt': Permission denied
student@8a7eb27d1918:/srv/practice$ ls -l readonly.txt
-r--r--r-- 1 student student 6 Dec 10 14:50 readonly.txt
```

권한 복구:

```text
student@8a7eb27d1918:/srv/practice$ chmod u+w /srv/practice
student@8a7eb27d1918:/srv/practice$ ls -ld /srv/practice
drwxr-xr-x 2 student student 4096 Dec 10 14:50 /srv/practice
```

**두 결과가 달랐던 이유:**
파일을 지울 수 있는지는 파일의 권한이 아니라 폴더의 쓰기 권한이 정한다.
왜냐하면 파일을 지우는 것은 폴더의 목록에서 파일 이름을 지우는 일이기 때문이다.

## 5. 공유 디렉터리

```text
root@8a7eb27d1918:/srv/practice# chgrp devteam /srv/practice/shared
student@8a7eb27d1918:/srv/practice$ chmod 770 /srv/practice/shared
student@8a7eb27d1918:/srv/practice$ ls -ld /srv/practice/shared
drwxrwx--- 2 student devteam 4096 Dec 10 14:52 /srv/practice/shared
devuser@8a7eb27d1918:/srv/practice$ touch /srv/practice/shared/memo.txt
devuser@8a7eb27d1918:/srv/practice$ echo 'team memo' > /srv/practice/shared/memo.txt
devuser@8a7eb27d1918:/srv/practice$ cat /srv/practice/shared/memo.txt
team memo
devuser@8a7eb27d1918:/srv/practice$ ls -l /srv/practice/shared
total 4
-rw-r--r-- 1 devuser devuser 10 Dec 10 14:55 memo.txt
guestuser@8a7eb27d1918:/srv/practice$ ls /srv/practice/shared
ls: cannot open directory '/srv/practice/shared': Permission denied
guestuser@8a7eb27d1918:/srv/practice$ touch /srv/practice/shared/memo2.txt
touch: cannot touch '/srv/practice/shared/memo2.txt': Permission denied
devuser@8a7eb27d1918:/srv/practice$ ls -l /srv/practice/shared
total 4
-rw-r--r-- 1 devuser devuser 10 Dec 10 14:55 memo.txt
guestuser@8a7eb27d1918:/srv/practice$ id
uid=1003(guestuser) gid=1004(guestuser) groups=1004(guestuser)
```

✏️ **거부를 만든 자리와 이유:**
거부를 만든 것은 "기타" 자리이다. guestuser는 폴더의 주인(student)도 아니고 devteam 그룹도 아니어서 기타에 해당하는데, 770의 마지막 숫자가 0이라 아무것도 할 수 없다.

## 6. 프로세스 실행 계정

`sleep 300`을 student 계정과 root 계정으로 하나씩 띄운 뒤, student가 확인했다.

```text
student$ ps -eo user:20,pid,args | grep "sleep 300"
student                  648 sleep 300
root                     654 sleep 300
student$ kill 654
bash: line 1: kill: (654) - Operation not permitted
student$ ps -o user:20,pid,args -p 654
USER                     PID COMMAND
root                     654 sleep 300
```

✏️ **두 프로세스의 차이, sudo를 써야 하는 범위:**
프로세스는 실행한 계정의 권한을 가진다. student는 자기 프로세스는 끝낼 수 있지만 root의 프로세스는 끝낼 수 없다. sudo는 계정을 만들거나 다른 사람의 것을 바꿀 때처럼 관리자 권한이 꼭 필요한 곳에만 쓴다.
