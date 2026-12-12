# 권한 거부 3가지의 재현과 복구

> ✏️ **제출 전에 지울 안내:** 아래 출력은 AI가 이 컨테이너에서 실행해 얻은 것입니다. `실습순서.md` 4단계를 직접 실행해 본인 출력으로 바꾸고, ✏️ 설명은 본인 말로 고치세요.

모두 일반 계정 `student`로, `/srv/practice` 안에서 실행했습니다.

## 1. 읽기 거부

```text
student@8a7eb27d1918:/srv/practice$ echo secret > note.txt
student@8a7eb27d1918:/srv/practice$ chmod u-r note.txt
student@8a7eb27d1918:/srv/practice$ cat note.txt
cat: note.txt: Permission denied
student@8a7eb27d1918:/srv/practice$ ls -l note.txt
--w-r--r-- 1 student student 7 Dec 10 14:55 note.txt
student@8a7eb27d1918:/srv/practice$ chmod u+r note.txt
student@8a7eb27d1918:/srv/practice$ cat note.txt
secret
```

- 원인 확인 명령: `ls -l note.txt`
- 복구 명령: `chmod u+r note.txt`
- ✏️ 원인: 파일 주인의 읽기(r) 권한이 없었다. 그룹과 기타에는 r이 있어도, 내가 주인이면 주인 자리만 검사한다.

## 2. 실행 거부 (종료 코드 126)

```text
student@8a7eb27d1918:/srv/practice$ chmod 644 run.sh
student@8a7eb27d1918:/srv/practice$ ./run.sh; echo $?
bash: line 1: ./run.sh: Permission denied
126
student@8a7eb27d1918:/srv/practice$ ls -l run.sh
-rw-r--r-- 1 student student 19 Dec 10 14:55 run.sh
student@8a7eb27d1918:/srv/practice$ chmod u+x run.sh
student@8a7eb27d1918:/srv/practice$ ./run.sh; echo $?
student
0
```

`run.sh`는 `#!/bin/bash`와 `whoami` 두 줄짜리 파일입니다.

- 원인 확인 명령: `ls -l run.sh`, `echo $?`
- 복구 명령: `chmod u+x run.sh`
- ✏️ 원인: 실행(x) 권한이 없었다. 126은 파일은 찾았지만 실행할 수 없다는 뜻이다.

## 3. 디렉터리 진입 거부

```text
student@8a7eb27d1918:/srv/practice$ mkdir -p box
student@8a7eb27d1918:/srv/practice$ chmod u-x box
student@8a7eb27d1918:/srv/practice$ cd box
bash: line 1: cd: box: Permission denied
student@8a7eb27d1918:/srv/practice$ ls -ld box
drw-r-xr-x 2 student student 4096 Dec 10 14:55 box
student@8a7eb27d1918:/srv/practice$ chmod u+x box
student@8a7eb27d1918:/srv/practice$ cd box && pwd
/srv/practice/box
```

- 원인 확인 명령: `ls -ld box`
- 복구 명령: `chmod u+x box`
- ✏️ 원인: 폴더의 x 권한은 "들어가기"인데, 주인의 x가 없었다.

## ✏️ 같은 "Permission denied"를 어떻게 구분했나

1. 무엇을 하려다 거부됐는지 본다: 읽기(`cat`), 실행(`./`), 들어가기(`cd`).
2. `ls -l`(파일) 또는 `ls -ld`(폴더)로 권한을 본다.
3. `id`로 내가 주인인지, 그룹인지, 기타인지 확인하고 그 자리의 r, w, x를 본다.
