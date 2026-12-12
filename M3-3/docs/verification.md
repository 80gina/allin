# 검사 기록 (미션 3-3)

## 자동 검사

임시 git 저장소와 가짜 AI 서버를 사용했습니다. 실행: `python -m unittest discover tests -v`

```text
test_auth_error (test_gitgen.CliTest.test_auth_error) ... ok
test_commit_calls_once_with_options (test_gitgen.CliTest.test_commit_calls_once_with_options) ... ok
test_does_not_commit (test_gitgen.CliTest.test_does_not_commit) ... ok
test_missing_key (test_gitgen.CliTest.test_missing_key) ... ok
test_network_error (test_gitgen.CliTest.test_network_error) ... ok
test_no_changes (test_gitgen.CliTest.test_no_changes) ... ok
test_not_a_repository (test_gitgen.CliTest.test_not_a_repository) ... ok
test_pr_has_three_sections (test_gitgen.CliTest.test_pr_has_three_sections) ... ok
test_safe_mode_hides_secrets (test_gitgen.CliTest.test_safe_mode_hides_secrets) ... ok
test_code_fence_removed (test_gitgen.RuleTest.test_code_fence_removed) ... ok
test_parse_status (test_gitgen.RuleTest.test_parse_status) ... ok
test_secret_file_and_limits (test_gitgen.RuleTest.test_secret_file_and_limits) ... ok
test_title_limits (test_gitgen.RuleTest.test_title_limits) ... ok

----------------------------------------------------------------------
Ran 13 tests in 21.023s

OK
```

## 실제 AI API 실행

Gemini API(`gemini-flash-latest`)로 실행한 출력 원문입니다. 보낸 코드는 검사용 가상 예제입니다.

```text
$ python main.py commit
[INFO] Git status 수집 완료: 1개 파일 변경 감지
[INFO] Git diff 수집 완료: 10줄
[INFO] 안전 모드: 비밀값 0곳 가림, 제외 파일 0개, 보내는 diff 10줄
[INFO] AI API 요청 중... (이번 실행의 호출 횟수: 1)
[DONE] 커밋 메시지 생성 완료

--- Commit Message ---
feat: hello.py에 greet 함수 추가

- hello.py에서 기존 print('hi') 코드를 제거하고 greet 함수 정의
- hello.py에 전달된 name이 비어 있으면 '손님'으로 처리하여 인사 문자열을 반환하도록 구현
----------------------
[INFO] 초안입니다. 읽어 보고 고친 뒤에 사용하세요.

$ python main.py pr --reason "이름을 넣어 인사하려고"
[INFO] Git status 수집 완료: 1개 파일 변경 감지
[INFO] Git diff 수집 완료: 10줄
[INFO] 현재 브랜치: feature/greeting
[INFO] 안전 모드: 비밀값 0곳 가림, 제외 파일 0개, 보내는 diff 10줄
[INFO] AI API 요청 중... (이번 실행의 호출 횟수: 1)
[DONE] PR 초안 생성 완료

--- PR Title ---
feat: 이름을 포함하여 인사하는 greet 함수 추가

--- PR Body ---
## Why
- 이름을 넣어 인사하기 위해

## What
- 기존 `print('hi')` 코드 삭제
- 이름을 받아 인사말 문자열을 반환하는 `greet(name)` 함수 추가
- `name`이 비어 있거나 공백만 있는 경우 기본값으로 '손님'을 사용하도록 처리

## How to Test
- `greet` 함수를 호출하여 이름 전달 시 '안녕하세요, {name}님' 형식으로 반환되는지 확인
- `greet` 함수에 빈 문자열이나 공백을 전달했을 때 '안녕하세요, 손님님'으로 반환되는지 확인
----------------------
[INFO] 초안입니다. 읽어 보고 고친 뒤에 사용하세요.
```
