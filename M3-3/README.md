# AI 커밋·PR 초안 도우미 (미션 3-3)

`git status`와 `git diff`를 읽어 AI(Google Gemini)에게 보내고, 커밋 메시지와 PR 초안을 터미널에 보여 줍니다.
commit·push·PR 생성은 **하지 않습니다.** 읽어 보고 직접 사용합니다.

## 설치

Python 3.10 이상과 Git만 있으면 됩니다. 추가로 설치할 패키지는 없습니다(표준 라이브러리만 사용).

## API 키 설정

1. https://aistudio.google.com/apikey 에서 키를 만듭니다.
2. 터미널에 환경변수로 넣습니다. 코드나 파일에는 적지 않습니다.

```powershell
$env:AI_API_KEY = "YOUR_KEY"
```

```bash
export AI_API_KEY="YOUR_KEY"
```

## 사용법

초안을 만들 **프로젝트의 루트 폴더**에서 실행합니다. `main.py`는 이 도구가 있는 경로로 적습니다.

```bash
python main.py commit
python main.py pr --reason "로그인 오류를 고치려고"
```

| 옵션 | 기본값 | 뜻 |
|---|---|---|
| `--model` | `gemini-flash-latest` | 사용할 AI 모델 |
| `--temperature` | `0.3` | 낮으면 일정한 답, 높으면 다양한 답 |
| `--max-tokens` | `4096` | 답의 최대 길이. 작으면 중간에 끊기거나 빈 답이 됩니다 |
| `--safe-mode` / `--no-safe-mode` | 켜짐 | 비밀값 가리기와 보내는 양 제한 |
| `--reason` | 없음 | 변경한 이유. 적으면 Why 항목이 정확해집니다 |

## 출력 예시

아래는 **가짜 AI 서버**로 실행한 출력입니다. 화면 모양을 보여 주는 것이고, 문장은 실제 AI의 답이 아닙니다. 실제 Gemini로 실행한 출력은 [검사 기록](docs/verification.md)에 있습니다.

```text
$ python main.py commit
[INFO] Git status 수집 완료: 1개 파일 변경 감지
[INFO] Git diff 수집 완료: 8줄
[INFO] 안전 모드: 비밀값 0곳 가림, 제외 파일 0개, 보내는 diff 8줄
[INFO] AI API 요청 중... (이번 실행의 호출 횟수: 1)
[DONE] 커밋 메시지 생성 완료

--- Commit Message ---
feat: greet 함수 추가

- hello.py 에 이름을 받아 인사하는 greet 함수 추가
----------------------
[INFO] 초안입니다. 읽어 보고 고친 뒤에 사용하세요.
```

```text
$ python main.py pr --reason 이름을 넣어 인사하려고
[INFO] Git status 수집 완료: 1개 파일 변경 감지
[INFO] Git diff 수집 완료: 8줄
[INFO] 현재 브랜치: feature/greeting
[INFO] 안전 모드: 비밀값 0곳 가림, 제외 파일 0개, 보내는 diff 8줄
[INFO] AI API 요청 중... (이번 실행의 호출 횟수: 1)
[DONE] PR 초안 생성 완료

--- PR Title ---
feat: 이름을 넣어 인사하는 기능 추가

--- PR Body ---
## Why
- 고정된 인사말 대신 이름이 필요함

## What
- hello.py 에 greet 함수 추가

## How to Test
- greet('영드림') 결과 확인
----------------------
[INFO] 초안입니다. 읽어 보고 고친 뒤에 사용하세요.
```

## 팀 규칙과 미리 보기 (보너스)

| 옵션 | 하는 일 |
| --- | --- |
| `--convention convention.example.json` | 팀 커밋 규칙 적용 |
| `--preview` | AI를 부르지 않고 보낼 내용만 보기 (키 필요 없음) |

자세한 기록: [docs/bonus.md](docs/bonus.md)

## 오류와 빈 상태

```text
$ python main.py commit
[INFO] 변경 사항이 없습니다. 생성하지 않고 종료합니다.
```

```text
$ python main.py commit
[INFO] Git status 수집 완료: 1개 파일 변경 감지
[INFO] Git diff 수집 완료: 8줄
[ERROR] AI_API_KEY 환경변수가 설정되지 않았습니다.
  PowerShell 예) $env:AI_API_KEY = "YOUR_KEY"
  bash 예)       export AI_API_KEY="YOUR_KEY"
```

```text
$ python main.py commit
[INFO] Git status 수집 완료: 1개 파일 변경 감지
[INFO] Git diff 수집 완료: 8줄
[INFO] 안전 모드: 비밀값 0곳 가림, 제외 파일 0개, 보내는 diff 8줄
[INFO] AI API 요청 중... (이번 실행의 호출 횟수: 1)
[ERROR] AI API 호출 실패: HTTP 401 인증 실패: API 키를 확인하세요 (API key not valid)
```

## 결과 다듬기 (후처리)

AI를 다시 부르지 않고 프로그램이 고칩니다. 그래서 실행 1회에 API 호출도 1회입니다.

- 커밋 제목: 72자를 넘으면 줄이고, 50자를 넘으면 알려 줍니다.
- PR 제목: 80자까지.
- PR 본문: `Why`, `What`, `How to Test`가 비면 "직접 작성" 자리를 만들고 알려 줍니다.

## 주의: 민감정보

`git diff`는 외부 AI 서비스로 전송됩니다. 안전 모드(기본 켜짐)는 다음을 합니다.

- API 키 모양, 비밀번호·토큰 대입문, 개인키, 이메일, 휴대전화 번호를 `[가림]`으로 바꿉니다.
- `.env`, `*.pem`, `*.key`, 서비스 계정 JSON 같은 파일의 내용은 보내지 않습니다.
- 파일 10개, 200줄까지만 보냅니다.

모양으로 찾기 때문에 **모든 비밀값을 잡지는 못합니다.** 회사 코드나 개인정보가 있는 저장소에서는 먼저 `git diff`를 직접 확인하세요.

## 비용과 요청 횟수

`commit`, `pr`은 각각 API를 1번 부릅니다. 무료 요금제에는 분당·하루 요청 한도가 있고, 넘으면 `HTTP 429`가 나옵니다. 변경을 작게 나눠 쓰면 비용이 적고 결과도 정확합니다.

## 폴더 구조

```text
M3-3/
├── main.py              # 명령과 옵션, 전체 흐름
├── gitgen/
│   ├── git_info.py      # git status / diff 읽기
│   ├── safety.py        # 안전 모드
│   ├── prompts.py       # AI에게 보내는 요청문
│   ├── ai_client.py     # REST 호출과 오류 처리
│   └── format_rules.py  # 길이·형식 다듬기
├── tests/test_gitgen.py
└── docs/verification.md
```

## ✏️ 설명 (초안 — 본인 말로 고치세요)

- **요청과 응답:** 주소에 모델 이름을 넣고, 머리말에 키를, 본문에 요청문과 설정값을 JSON으로 담아 보냅니다. 답에서 글자만 꺼내고, 실패하면 상태 번호에 맞는 안내를 보여 줍니다.
- **temperature와 max_tokens:** temperature는 답이 얼마나 다양할지, max_tokens는 얼마나 길게 쓸지를 정합니다. 커밋 메시지는 일정해야 해서 temperature를 낮게 두었습니다.
- **후처리를 고른 이유:** 다시 생성하면 호출이 늘고, 또 틀릴 수 있습니다. 길이와 제목 같은 규칙은 코드가 확실하게 고칠 수 있습니다.

## 발표 자료

- 발표자료: [docs/발표자료.md](docs/발표자료.md)
- 시연 시나리오: [docs/시연시나리오.md](docs/시연시나리오.md)
