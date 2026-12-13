# 보너스: 계정별 접근 범위

칸에는 "됨" 또는 거부 메시지 원문을 적었습니다.

> 본인이 `student` 계정에서 [직접실행.sh](../직접실행.sh)를 실행해 얻은 출력 원문입니다(2026-12-13 04:37:25, 컨테이너 시각).

| 계정 | 디렉터리 | 목록 읽기 | 파일 만들기 | 진입 |
| --- | --- | --- | --- | --- |
| student | /srv/practice | 됨 | 됨 | 됨 |
| student | /srv/practice/shared | 됨 | 됨 | 됨 |
| devuser | /srv/practice | 됨 | `touch: cannot touch '/srv/practice/t_devuser': Permission denied` | 됨 |
| devuser | /srv/practice/shared | 됨 | 됨 | 됨 |
| guestuser | /srv/practice | 됨 | `touch: cannot touch '/srv/practice/t_guestuser': Permission denied` | 됨 |
| guestuser | /srv/practice/shared | `ls: cannot open directory '/srv/practice/shared': Permission denied` | `touch: cannot touch '/srv/practice/shared/t_guestuser': Permission denied` | `bash: line 1: cd: /srv/practice/shared: Permission denied` |

## 실행 출력

```text
-- student /srv/practice
$ sudo -u student ls /srv/practice > /dev/null && echo '목록 읽기 됨'
목록 읽기 됨
$ sudo -u student touch /srv/practice/t_student && echo '파일 만들기 됨' && sudo -u student rm /srv/practice/t_student
파일 만들기 됨
$ sudo -u student bash -c 'cd /srv/practice' && echo '진입 됨'
진입 됨
-- student /srv/practice/shared
$ sudo -u student ls /srv/practice/shared > /dev/null && echo '목록 읽기 됨'
목록 읽기 됨
$ sudo -u student touch /srv/practice/shared/t_student && echo '파일 만들기 됨' && sudo -u student rm /srv/practice/shared/t_student
파일 만들기 됨
$ sudo -u student bash -c 'cd /srv/practice/shared' && echo '진입 됨'
진입 됨
-- devuser /srv/practice
$ sudo -u devuser ls /srv/practice > /dev/null && echo '목록 읽기 됨'
목록 읽기 됨
$ sudo -u devuser touch /srv/practice/t_devuser && echo '파일 만들기 됨' && sudo -u devuser rm /srv/practice/t_devuser
touch: cannot touch '/srv/practice/t_devuser': Permission denied
$ sudo -u devuser bash -c 'cd /srv/practice' && echo '진입 됨'
진입 됨
-- devuser /srv/practice/shared
$ sudo -u devuser ls /srv/practice/shared > /dev/null && echo '목록 읽기 됨'
목록 읽기 됨
$ sudo -u devuser touch /srv/practice/shared/t_devuser && echo '파일 만들기 됨' && sudo -u devuser rm /srv/practice/shared/t_devuser
파일 만들기 됨
$ sudo -u devuser bash -c 'cd /srv/practice/shared' && echo '진입 됨'
진입 됨
-- guestuser /srv/practice
$ sudo -u guestuser ls /srv/practice > /dev/null && echo '목록 읽기 됨'
목록 읽기 됨
$ sudo -u guestuser touch /srv/practice/t_guestuser && echo '파일 만들기 됨' && sudo -u guestuser rm /srv/practice/t_guestuser
touch: cannot touch '/srv/practice/t_guestuser': Permission denied
$ sudo -u guestuser bash -c 'cd /srv/practice' && echo '진입 됨'
진입 됨
-- guestuser /srv/practice/shared
$ sudo -u guestuser ls /srv/practice/shared > /dev/null && echo '목록 읽기 됨'
ls: cannot open directory '/srv/practice/shared': Permission denied
$ sudo -u guestuser touch /srv/practice/shared/t_guestuser && echo '파일 만들기 됨' && sudo -u guestuser rm /srv/practice/shared/t_guestuser
touch: cannot touch '/srv/practice/shared/t_guestuser': Permission denied
$ sudo -u guestuser bash -c 'cd /srv/practice/shared' && echo '진입 됨'
bash: line 1: cd: /srv/practice/shared: Permission denied
```
