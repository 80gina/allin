# 보너스 과제

## 1. 도구로 실제 PR 만들기

**미실행.** GitHub에 브랜치를 올리고 PR을 만드는 일이라 본인 확인 뒤에 합니다.

## 2. 커밋 컨벤션 커스터마이징

`--convention 파일.json`으로 팀 규칙을 넣습니다. `types`와 `rules`는 요청문에 더하고, `title_prefix`는 AI에게 맡기지 않고 코드에서 붙입니다. 예시는 `convention.example.json`입니다.

요청문에 추가되는 부분(규칙 없음일 때는 이 부분이 없습니다):

```text
[팀 규칙] 위의 형식과 다르면 이 규칙을 따른다.
- 종류는 feat, fix, docs 중 하나만 쓴다.
- 요약은 '추가', '수정', '삭제' 같은 명사로 끝낸다
- 불릿은 '파일이름: 한 일' 모양으로 쓴다
```

실제 AI로 적용 전후를 비교한 결과는 **미실행**입니다.

## 3. 안전 모드 강화

추가한 가림 대상: Slack 토큰, `Bearer` 토큰, 주소에 든 아이디:비밀번호, 주민등록번호 모양. `--preview`는 AI를 부르지 않고 보낼 내용만 보여 줘서 키 없이 비교할 수 있습니다. 아래 값은 모두 가짜입니다.

### 안전 모드 ON

```text
$ python main.py commit --preview --safe-mode
[INFO] Git status 수집 완료: 1개 파일 변경 감지
[INFO] Git diff 수집 완료: 11줄
[INFO] 안전 모드: 비밀값 5곳 가림, 제외 파일 0개, 보내는 diff 11줄
...
[git status]
M settings.py

[git diff]
diff --git a/settings.py b/settings.py
index c7d5d42..e431979 100644
--- a/settings.py
+++ b/settings.py
@@ -1 +1,6 @@
 DEBUG = False
+ADMIN = "[가림]"
+PHONE = "[가림]"
+DB_URL = "postgres://[가림]@db.local/app"
+API_KEY = "[가림]"
+HEADER = "Authorization: Bearer [가림]"
```

### 안전 모드 OFF

```text
$ python main.py commit --preview --no-safe-mode
[INFO] Git status 수집 완료: 1개 파일 변경 감지
[INFO] Git diff 수집 완료: 11줄
[WARN] 안전 모드가 꺼져 있습니다. diff 전체가 그대로 전송됩니다.
...
[git status]
M settings.py

[git diff]
diff --git a/settings.py b/settings.py
index c7d5d42..e431979 100644
--- a/settings.py
+++ b/settings.py
@@ -1 +1,6 @@
 DEBUG = False
+ADMIN = "admin@example.com"
+PHONE = "010-0000-0000"
+DB_URL = "postgres://admin:fakepass123@db.local/app"
+API_KEY = "not-a-real-key-000"
+HEADER = "Authorization: Bearer faketoken1234567890abcdef"
```

## 한계

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요.

정해 둔 모양만 가립니다. 이름 없이 적힌 비밀번호나 사람 이름은 가리지 못하므로, 보내기 전에 `--preview`로 확인합니다.
