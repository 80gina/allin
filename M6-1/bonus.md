# 보너스 과제: 인덱스, 조인과 서브쿼리 비교

`python bonus.py`는 메모리 안에 새 DB를 만들어 실행하므로 `studycafe.db`를 바꾸지 않습니다.

```text
$ python bonus.py
SQLite 3.50.4

== 1. 인덱스 추가 전
sql> SELECT reservation_id, start_at, hours FROM reservation WHERE member_id = 3 ORDER BY start_at
  SCAN reservation
  USE TEMP B-TREE FOR ORDER BY

sql> CREATE INDEX idx_reservation_member ON reservation (member_id, start_at)

== 1. 인덱스 추가 후
  SEARCH reservation USING INDEX idx_reservation_member (member_id=?)
  결과 2행, 추가 전후 같음: True

== 2. 조인
SELECT DISTINCT m.member_id, m.name
FROM member AS m
INNER JOIN reservation AS r ON r.member_id = m.member_id
INNER JOIN payment AS p ON p.reservation_id = r.reservation_id
ORDER BY m.member_id
  SCAN r USING COVERING INDEX sqlite_autoindex_reservation_1
  SEARCH m USING INTEGER PRIMARY KEY (rowid=?)
  SEARCH p USING COVERING INDEX sqlite_autoindex_payment_1 (reservation_id=?)
  USE TEMP B-TREE FOR DISTINCT
  USE TEMP B-TREE FOR ORDER BY
  결과 7행: 회원가온, 회원나래, 회원다온, 회원라온, 회원마루, 회원바다, 회원새별

== 2. 서브쿼리
SELECT m.member_id, m.name
FROM member AS m
WHERE EXISTS (SELECT 1 FROM reservation AS r
              INNER JOIN payment AS p ON p.reservation_id = r.reservation_id
              WHERE r.member_id = m.member_id)
ORDER BY m.member_id
  SCAN m
  CORRELATED SCALAR SUBQUERY 1
  SCAN r USING COVERING INDEX sqlite_autoindex_reservation_1
  SEARCH p USING COVERING INDEX sqlite_autoindex_payment_1 (reservation_id=?)
  결과 7행: 회원가온, 회원나래, 회원다온, 회원라온, 회원마루, 회원바다, 회원새별

두 방식의 결과가 같음: True
```

## 1. 인덱스

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요.

"이 회원의 예약 내역"은 마이페이지처럼 자주 여는 조회라 `member_id`를 골랐고, 시작 시각순으로 보여 주므로 `start_at`을 뒤에 붙였습니다. 추가 전에는 표 전체를 읽고(`SCAN`) 따로 정렬했지만, 추가 후에는 해당 회원의 줄만 찾고(`SEARCH`) 정렬도 생략합니다. 결과는 같습니다. 샘플이 20행이라 걸리는 시간 차이는 재지 않았습니다. 인덱스는 저장할 때마다 함께 고쳐야 해서 쓰기는 조금 느려집니다.

## 2. 조인과 서브쿼리

질문: "결제한 적 있는 회원은 누구인가?"

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요.

| 방식 | 장점 | 단점 |
| --- | --- | --- |
| 조인 | 연결한 표의 값(결제 금액 등)을 함께 보여 줄 수 있음 | 결제가 여러 건이면 회원이 반복돼 `DISTINCT`가 필요 |
| `EXISTS` 서브쿼리 | "있는가"라는 질문이 그대로 읽히고 중복이 생기지 않음 | 안쪽 표의 값은 결과에 넣을 수 없음 |

회원 이름만 필요하므로 이 질문에는 서브쿼리를 고릅니다.
