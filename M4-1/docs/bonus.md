# 보너스: 계정별 접근 범위

칸에는 "됨" 또는 거부 메시지 원문을 적었습니다.

> ✏️ **제출 전에 지울 안내:** AI가 이 컨테이너에서 실행해 얻은 결과입니다. `실습순서.md` 6단계로 직접 확인하세요.

| 계정 | 디렉터리 | 목록 읽기 | 파일 만들기 | 진입 |
| --- | --- | --- | --- | --- |
| student | /srv/practice | 됨 | 됨 | 됨 |
| student | /srv/practice/shared | 됨 | 됨 | 됨 |
| devuser | /srv/practice | 됨 | `touch: cannot touch '/srv/practice/t_devuser': Permission denied` | 됨 |
| devuser | /srv/practice/shared | 됨 | 됨 | 됨 |
| guestuser | /srv/practice | 됨 | `touch: cannot touch '/srv/practice/t_guestuser': Permission denied` | 됨 |
| guestuser | /srv/practice/shared | `ls: cannot open directory '/srv/practice/shared': Permission denied` | `touch: cannot touch '/srv/practice/shared/t_guestuser': Permission denied` | `bash: line 1: cd: /srv/practice/shared: Permission denied` |
