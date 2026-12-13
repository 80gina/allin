# 나만의 용돈 기입장

수입과 지출을 파일에 저장하는 콘솔 가계부입니다. Python 표준 라이브러리만 씁니다.

## 실행 방법

Python 3.10 이상이 필요합니다. 이 폴더에서 실행합니다.

```powershell
python -m budget_app -help
```

모든 명령 뒤에 `-help`를 붙이면 사용법이 나옵니다. 옵션은 `-month`와 `--month` 둘 다 됩니다.

## 주요 명령

| 하는 일 | 명령 예 |
| --- | --- |
| 거래 추가 (질문에 답하기) | `python -m budget_app add` |
| 최신 목록 | `python -m budget_app list -limit 5` |
| 검색 | `python -m budget_app search -from 2024-01-01 -to 2024-01-31 -category food -type expense -q 점심 -tag meal` |
| 월별 요약 | `python -m budget_app summary -month 2024-01 -top 3` |
| 예산 설정 / 보기 | `python -m budget_app budget set -month 2024-01 -amount 500000` / `budget show -month 2024-01` |
| 카테고리 | `python -m budget_app category list` / `category add` / `category remove food` |
| 수정 | `python -m budget_app update -id TX-000001 -amount 20000` |
| 삭제 | `python -m budget_app delete -id TX-000001` |
| 내보내기 | `python -m budget_app export -out export.csv -month 2024-01` |
| 가져오기 | `python -m budget_app import -from import.csv` |

실행 화면은 [docs/run.md](docs/run.md)에 있습니다.

- 발표자료: [docs/발표자료.md](docs/발표자료.md)
- 시연 시나리오: [docs/시연시나리오.md](docs/시연시나리오.md)

## 정한 규칙

- **수정(update)은 옵션 방식**입니다. 바꿀 항목만 `-date -type -category -amount -memo -tags`로 줍니다.
- **카테고리 파일이 비어 있으면** `food, transport, rent, salary, etc`를 자동으로 만듭니다.
- **사용 중인 카테고리는 삭제할 수 없습니다.**
- 가져오기에서 잘못된 줄은 이유를 알려 주고 건너뜁니다.
- 성공하면 종료 코드 0, 오류는 1, 명령을 잘못 쓰면 2입니다.

## 저장 파일

기본 폴더는 `./data`이고 `-data-dir 폴더`로 바꿀 수 있습니다. 형식은 JSONL(한 줄에 데이터 하나), UTF-8입니다.

| 파일 | 한 줄의 모양 |
| --- | --- |
| `transactions.jsonl` | `{"id": "TX-000001", "date": "2024-01-10", "type": "expense", "category": "rent", "amount": 150000, "memo": "월세", "tags": []}` |
| `categories.jsonl` | `{"name": "food"}` |
| `budgets.jsonl` | `{"month": "2024-01", "amount": 500000}` |

## import / export CSV 형식

UTF-8, 첫 줄은 헤더입니다.

| column | required | 설명 |
| --- | --- | --- |
| date | Y | YYYY-MM-DD |
| type | Y | income / expense |
| category | Y | 등록된 카테고리 |
| amount | Y | 양의 정수 |
| memo | N | 문자열 |
| tags | N | 쉼표(,)로 구분한 문자열 |

## 구조

| 파일 | 계층 | 책임 |
| --- | --- | --- |
| `budget_app/models.py` | 모델 | 데이터 모양(`Transaction`, `Summary`)과 입력 검증 |
| `budget_app/repository.py` | 저장소 | 파일 읽기와 쓰기 |
| `budget_app/service.py` | 서비스 | 검색, 요약, 카테고리 규칙, CSV |
| `budget_app/cli.py` | 화면 | 명령 해석과 출력 |
| `budget_app/decorators.py` | 공통 | 오류 처리, 실행 시간 측정 |

## 설명

> ✏️ 아래는 초안입니다. 평가에서 설명해야 하는 내용이니 본인 말로 고쳐 쓰세요.

### 계층을 나눈 이유
화면, 규칙, 저장을 나누면 한 곳을 고쳐도 다른 곳이 덜 흔들립니다. 예를 들어 저장 형식을 CSV로 바꾸면 `repository.py`만 고치면 됩니다.

### `yield`로 한 줄씩 읽는 이유
`repository.read_jsonl`은 파일을 한 줄 읽고 `yield`로 넘긴 뒤, 다음 것을 달라고 할 때까지 멈춥니다. 거래가 아주 많아도 메모리에는 한 줄씩만 올라옵니다.
최신순 목록은 `heapq.nlargest`로 가장 최신 N건만 기억합니다.

### 데코레이터를 쓴 이유
`@handle_errors`는 "오류가 나면 원인과 힌트를 보여 주고 1로 끝낸다"를 한 곳에 모은 것입니다. 명령마다 같은 `try` 문을 반복하지 않아도 됩니다. `@measure_time`은 `-verbose`일 때 실행 시간을 보여 줍니다.

### 타입 힌트의 이점
`def newest(self, condition: Filter, limit: int) -> list[Transaction]` 만 보면 무엇을 넣고 무엇이 나오는지 알 수 있습니다. 편집기가 잘못 넣은 값을 미리 알려 주기도 합니다. 파이썬이 실행 중에 막아 주지는 않아서, 입력 검증은 따로 합니다.

### 파일을 안전하게 고치는 방법
수정과 삭제는 임시 파일에 전부 쓴 뒤 `os.replace`로 한 번에 바꿉니다. 쓰는 도중에 문제가 생겨도 원래 파일은 남습니다.

## 보너스 과제

`backup`, `recurring add/list/remove/apply`, 표 정렬, 저장 원자성: [docs/bonus.md](docs/bonus.md)
