# 실행 화면

실행 환경: Windows 11, Python 3.14.7. 데이터는 모두 가상의 값입니다.

## 1. 첫 실행과 거래 추가

```text
$ python -m budget_app category list
- food
- transport
- rent
- salary
- etc

$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-13-40
[오류] 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[힌트] 예: 2024-01-15
날짜(YYYY-MM-DD): 2024-01-10
타입(income/expense): spend
[오류] 타입은 income 또는 expense 만 됩니다: 'spend'
[힌트] 수입은 income, 지출은 expense
타입(income/expense): expense
카테고리: rent
금액(양수): -5
[오류] 금액은 0보다 큰 정수여야 합니다: '-5'
[힌트] 예: 15000 (쉼표 없이)
금액(양수): 150000
메모(선택): 월세
태그(쉼표로 구분, 없으면 엔터): 
[저장 완료] id=TX-000001

$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-01-12
타입(income/expense): expense
카테고리: transport
금액(양수): 20000
메모(선택): 교통카드 충전
태그(쉼표로 구분, 없으면 엔터): 
[저장 완료] id=TX-000002

$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-01-14
타입(income/expense): income
카테고리: salary
금액(양수): 3000000
메모(선택): 1월 급여
태그(쉼표로 구분, 없으면 엔터): 
[저장 완료] id=TX-000003

$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-01-15
타입(income/expense): expense
카테고리: food
금액(양수): 15000
메모(선택): 점심
태그(쉼표로 구분, 없으면 엔터): meal
[저장 완료] id=TX-000004
```

## 2. 목록

```text
$ python -m budget_app list -limit 3
TX-000004 | 2024-01-15 | expense | food | 15000 | 점심 #meal
TX-000003 | 2024-01-14 | income  | salary | 3000000 | 1월 급여
TX-000002 | 2024-01-12 | expense | transport | 20000 | 교통카드 충전
```

## 3. 검색

```text
$ python -m budget_app search -category food
TX-000004 | 2024-01-15 | expense | food | 15000 | 점심 #meal

$ python -m budget_app search -from 2024-01-11 -to 2024-01-14
TX-000003 | 2024-01-14 | income  | salary | 3000000 | 1월 급여
TX-000002 | 2024-01-12 | expense | transport | 20000 | 교통카드 충전

$ python -m budget_app search -type expense -q 카드
TX-000002 | 2024-01-12 | expense | transport | 20000 | 교통카드 충전

$ python -m budget_app search --tag meal
TX-000004 | 2024-01-15 | expense | food | 15000 | 점심 #meal

$ python -m budget_app search -q 없는말
데이터 없음
```

## 4. 카테고리

```text
$ python -m budget_app category add
카테고리명: hobby
[저장 완료] category=hobby

$ python -m budget_app category list
- food
- transport
- rent
- salary
- etc
- hobby

$ python -m budget_app category remove food
[오류] 사용 중인 카테고리라 삭제할 수 없습니다: food (1건)
[힌트] update 로 그 거래의 카테고리를 바꾼 뒤 삭제하세요.
(종료 코드 1)

$ python -m budget_app category remove hobby
[삭제 완료] category=hobby
```

## 5. 예산과 월별 요약

```text
$ python -m budget_app budget set --month 2024-01 --amount 500000
[저장 완료] 2024-01 예산 500000원

$ python -m budget_app summary --month 2024-01 --top 3
총 수입: 3000000원
총 지출: 185000원
잔액: 2815000원
예산: 500000원 (사용률 37.0%)

지출 TOP 3
1) rent 150000원
2) transport 20000원
3) food 15000원

$ python -m budget_app budget set -month 2024-01 -amount 100000
[저장 완료] 2024-01 예산 100000원

$ python -m budget_app summary -month 2024-01
총 수입: 3000000원
총 지출: 185000원
잔액: 2815000원
예산: 100000원 (사용률 185.0%)
[경고] 예산을 85000원 초과했습니다.

지출 TOP 3
1) rent 150000원
2) transport 20000원
3) food 15000원

$ python -m budget_app summary -month 2023-05
2023-05: 데이터 없음
```

## 6. 수정과 삭제

```text
$ python -m budget_app update -id TX-000004 -amount 18000 -memo "점심과 커피"
[수정 완료] TX-000004 | 2024-01-15 | expense | food | 18000 | 점심과 커피 #meal

$ python -m budget_app update -id TX-999999 -amount 1
[오류] 없는 데이터입니다: id=TX-999999
[힌트] list 명령으로 id를 확인하세요.
(종료 코드 1)

$ python -m budget_app update -id TX-000004 -amount 0
[오류] 금액은 0보다 큰 정수여야 합니다: '0'
[힌트] 예: 15000 (쉼표 없이)
(종료 코드 1)

$ python -m budget_app delete --id TX-000002
[삭제 완료] id=TX-000002

$ python -m budget_app delete --id TX-000002
[오류] 없는 데이터입니다: id=TX-000002
[힌트] list 명령으로 id를 확인하세요.
(종료 코드 1)

$ python -m budget_app list
TX-000004 | 2024-01-15 | expense | food | 18000 | 점심과 커피 #meal
TX-000003 | 2024-01-14 | income  | salary | 3000000 | 1월 급여
TX-000001 | 2024-01-10 | expense | rent | 150000 | 월세
```

## 7. 내보내기와 가져오기

```text
$ python -m budget_app export --out export.csv --month 2024-01
[완료] export.csv (3 records)

$ type export.csv
date,type,category,amount,memo,tags
2024-01-10,expense,rent,150000,월세,
2024-01-14,income,salary,3000000,1월 급여,
2024-01-15,expense,food,18000,점심과 커피,meal

$ type import.csv
date,type,category,amount,memo,tags
2024-02-01,expense,food,9000,김밥,meal
2024-02-02,expense,transport,1500,버스,
2024-02-30,expense,food,5000,없는 날짜,
2024-02-03,expense,travel,70000,없는 카테고리,

$ python -m budget_app import --from import.csv
[건너뜀] 4번째 줄: 날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).
[건너뜀] 5번째 줄: 등록되지 않은 카테고리입니다: 'travel'
[완료] imported=2, skipped=2

$ python -m budget_app list -limit 3 -verbose
TX-000006 | 2024-02-02 | expense | transport | 1500 | 버스
TX-000005 | 2024-02-01 | expense | food | 9000 | 김밥 #meal
TX-000004 | 2024-01-15 | expense | food | 18000 | 점심과 커피 #meal
[실행 시간] list 9.9ms
```

## 8. 저장 파일

```text
$ type data\transactions.jsonl
{"id": "TX-000001", "date": "2024-01-10", "type": "expense", "category": "rent", "amount": 150000, "memo": "월세", "tags": []}
{"id": "TX-000003", "date": "2024-01-14", "type": "income", "category": "salary", "amount": 3000000, "memo": "1월 급여", "tags": []}
{"id": "TX-000004", "date": "2024-01-15", "type": "expense", "category": "food", "amount": 18000, "memo": "점심과 커피", "tags": ["meal"]}
{"id": "TX-000005", "date": "2024-02-01", "type": "expense", "category": "food", "amount": 9000, "memo": "김밥", "tags": ["meal"]}
{"id": "TX-000006", "date": "2024-02-02", "type": "expense", "category": "transport", "amount": 1500, "memo": "버스", "tags": []}

$ type data\categories.jsonl
{"name": "food"}
{"name": "transport"}
{"name": "rent"}
{"name": "salary"}
{"name": "etc"}

$ type data\budgets.jsonl
{"month": "2024-01", "amount": 100000}
```

## 9. 잘못된 입력

```text
$ python -m budget_app list -limit 0
[오류] 명령을 이해하지 못했습니다: argument -limit/--limit: 1 이상의 정수여야 합니다
[힌트] budget_app list -help 로 사용법을 확인하세요.
(종료 코드 2)

$ python -m budget_app summary -month 2024-13
[오류] 월 형식이 올바르지 않습니다 (YYYY-MM).
[힌트] 예: 2024-01
(종료 코드 1)

$ python -m budget_app export -out a.csv
[오류] 내보낼 기간이 필요합니다.
[힌트] -month 2024-01 또는 -from/-to 를 붙이세요.
(종료 코드 1)

$ python -m budget_app import -from nothing.csv
[오류] 파일이 없습니다: nothing.csv
[힌트] 파일 경로를 확인하세요.
(종료 코드 1)

$ python -m budget_app fly
[오류] 명령을 이해하지 못했습니다: argument 명령: invalid choice: 'fly' (choose from 'add', 'list', 'search', 'summary', 'budget', 'category', 'update', 'delete', 'import', 'export')
[힌트] budget_app -help 로 사용법을 확인하세요.
(종료 코드 2)

$ python -m budget_app add
날짜(YYYY-MM-DD): 2024-01-01

[오류] 입력이 중단됐습니다.
[힌트] 저장하지 않았습니다. 다시 실행하세요.
(종료 코드 1)

$ python -m budget_app list
[오류] 저장 파일이 손상됐습니다: data\transactions.jsonl 6번째 줄
[힌트] 그 줄을 고치거나 지운 뒤 다시 실행하세요.
(종료 코드 1)
```

## 10. 도움말

```text
$ python -m budget_app -help
usage: budget_app [-data-dir DATA_DIR] [-verbose] [-help] 명령 ...

콘솔 가계부

positional arguments:
  명령
    add                 거래 추가 (대화형)
    list                최신순 목록
    search              조건으로 검색
    summary             월별 요약
    budget              월 예산
    category            카테고리 관리
    update              거래 수정 (옵션으로 바꿀 항목만)
    delete              거래 삭제
    import              CSV 가져오기
    export              CSV 내보내기 (-month 또는 -from/-to 필요)

options:
  -data-dir, --data-dir DATA_DIR
                        저장 폴더 (기본: ./data)
  -verbose, --verbose   실행 시간 표시
  -help, --help, -h     사용 방법 보기

$ python -m budget_app search -help
usage: budget_app search [-data-dir DATA_DIR] [-verbose] [-help]
                         [-from DATE_FROM] [-to DATE_TO] [-category CATEGORY]
                         [-type TYPE] [-q QUERY] [-tag TAG] [-limit LIMIT]

조건으로 검색

options:
  -data-dir, --data-dir DATA_DIR
                        저장 폴더 (기본: ./data)
  -verbose, --verbose   실행 시간 표시
  -help, --help, -h     사용 방법 보기
  -from, --from DATE_FROM
                        시작 날짜 YYYY-MM-DD
  -to, --to DATE_TO     끝 날짜 YYYY-MM-DD
  -category, --category CATEGORY
                        카테고리
  -type, --type TYPE    income 또는 expense
  -q, --q QUERY         메모에 든 글자
  -tag, --tag TAG       태그
  -limit, --limit LIMIT
                        보여 줄 건수 (기본 50)
```
