# 보너스 과제

아래 출력은 빈 임시 폴더에서 실행한 것입니다. 외부 라이브러리는 쓰지 않았습니다.

## 1. 백업

`backup`은 저장 파일을 시각이 붙은 zip 하나로 묶어 `data/backups/`에 둡니다. 되돌릴 때는 압축을 풀어 `data/`에 덮어씁니다.

```text
$ python -m budget_app backup
[완료] data/backups/backup-20261212-220944.zip (4 files)

$ python -m budget_app backup
[완료] data/backups/backup-20261212-220944-2.zip (4 files)
```

## 2. 반복 내역

`recurring add/list/remove/apply`. 규칙은 `data/recurring.jsonl`에 저장합니다. 같은 달을 두 번 만들지 않고, 그 달에 없는 날짜(2월 31일)는 말일로 바꿉니다. 만든 거래에는 `recurring` 태그가 붙습니다.

```text
$ python -m budget_app recurring add -day 25 -type income -category salary -amount 3000000 -memo 월급
[저장 완료] id=R-001

$ python -m budget_app recurring add -day 31 -type expense -category rent -amount 150000 -memo 월세
[저장 완료] id=R-002

$ python -m budget_app recurring list
R-001 | 매월 25일 | income | salary | 3000000 | 월급
R-002 | 매월 31일 | expense | rent | 150000 | 월세

$ python -m budget_app recurring apply -month 2026-02
TX-000001 | 2026-02-25 | income  | salary | 3000000 | 월급 #recurring
TX-000002 | 2026-02-28 | expense | rent   |  150000 | 월세 #recurring
[완료] created=2, skipped=0

$ python -m budget_app recurring apply -month 2026-02
새로 만든 거래 없음
[완료] created=0, skipped=2

$ python -m budget_app recurring add -day 40 -type expense -category rent -amount 1
[오류] 날짜(일)는 1~31 이어야 합니다: '40'
[힌트] 예: -day 25
(종료 코드 1)

$ python -m budget_app recurring remove -id R-009
[오류] 없는 반복 규칙입니다: id=R-009
[힌트] recurring list 로 id를 확인하세요.
(종료 코드 1)

$ python -m budget_app category remove salary
[오류] 사용 중인 카테고리라 삭제할 수 없습니다: salary (1건)
[힌트] update 로 그 거래의 카테고리를 바꾼 뒤 삭제하세요.
(종료 코드 1)
```

## 3. 표 정렬

`list`와 `search`는 열 폭을 맞춰 출력합니다. 한글은 두 칸으로 셉니다. 코드는 `budget_app/formatter.py`에 분리했습니다.

```text
$ python -m budget_app add      (날짜 2026-02-03, food, 9000, 메모 '김치찌개 점심', 태그 meal 입력)
[저장 완료] id=TX-000003

$ python -m budget_app list
TX-000002 | 2026-02-28 | expense | rent   |  150000 | 월세 #recurring
TX-000001 | 2026-02-25 | income  | salary | 3000000 | 월급 #recurring
TX-000003 | 2026-02-03 | expense | food   |    9000 | 김치찌개 점심 #meal
```

## 4. 저장 원자성

`update`, `delete`, `import`, 반복 생성은 임시 파일에 모두 쓰고 `fsync`로 디스크에 내린 뒤 `os.replace`로 한 번에 바꿉니다. 중간에 실패해도 원본 파일은 그대로입니다. `add`는 한 줄을 덧붙이는 방식이라, 쓰는 도중 전원이 꺼지면 마지막 줄이 잘릴 수 있습니다. 이때는 몇 번째 줄이 손상됐는지 알려 줍니다.

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요. 반복 생성은 거래 파일을 먼저 바꾸고 규칙 파일을 나중에 바꿉니다. 그 사이에 멈추면 같은 달이 한 번 더 만들어질 수 있습니다.
