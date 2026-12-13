# 권한 거부 3가지의 재현과 복구

> 본인이 `student` 계정에서 [직접실행.sh](../직접실행.sh)를 실행해 얻은 출력 원문입니다(2026-12-13 04:37:25, 컨테이너 시각). `verify.sh: line 9:`는 스크립트 안에서 실행해 붙은 표시입니다.
>
> ✏️ 표시한 설명은 초안이니 본인 말로 고치세요.

모두 일반 계정 `student`로, `/srv/practice` 안에서 실행했습니다.

## 1. 읽기 거부

```text
$ echo secret > note.txt
$ chmod u-r note.txt
$ cat note.txt
cat: note.txt: Permission denied
$ ls -l note.txt
--w-r--r-- 1 student student 7 Dec 13 04:37 note.txt
$ chmod u+r note.txt
$ cat note.txt
secret
```

- 원인 확인 명령: `ls -l note.txt`
- 복구 명령: `chmod u+r note.txt`
- ✏️ 원인: 파일 주인의 읽기(r) 권한이 없었다. 그룹과 기타에는 r이 있어도, 내가 주인이면 주인 자리만 검사한다.

## 2. 실행 거부 (종료 코드 126)

```text
$ chmod 644 run.sh
$ ./run.sh; echo $?
verify.sh: line 9: ./run.sh: Permission denied
126
$ ls -l run.sh
-rw-r--r-- 1 student student 19 Dec 10 14:55 run.sh
$ chmod u+x run.sh
$ ./run.sh; echo $?
student
0
```

`run.sh`는 `#!/bin/bash`와 `whoami` 두 줄짜리 파일입니다.

- 원인 확인 명령: `ls -l run.sh`, `echo $?`
- 복구 명령: `chmod u+x run.sh`
- ✏️ 원인: 실행(x) 권한이 없었다. 126은 파일은 찾았지만 실행할 수 없다는 뜻이다.

## 3. 디렉터리 진입 거부

```text
$ mkdir -p box
$ chmod u-x box
$ cd box
verify.sh: line 9: cd: box: Permission denied
$ ls -ld box
drw-r-xr-x 2 student student 4096 Dec 10 14:55 box
$ chmod u+x box
$ cd box && pwd
/srv/practice/box
```

- 원인 확인 명령: `ls -ld box`
- 복구 명령: `chmod u+x box`
- ✏️ 원인: 폴더의 x 권한은 "들어가기"인데, 주인의 x가 없었다.

## ✏️ 같은 "Permission denied"를 어떻게 구분했나

1. 무엇을 하려다 거부됐는지 본다: 읽기(`cat`), 실행(`./`), 들어가기(`cd`).
2. `ls -l`(파일) 또는 `ls -ld`(폴더)로 권한을 본다.
3. `id`로 내가 주인인지, 그룹인지, 기타인지 확인하고 그 자리의 r, w, x를 본다.
