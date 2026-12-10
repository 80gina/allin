# 데이터 변경 및 입력 거부 관찰 기록

실행 환경: Windows 11, Python 3.14.7 내장 SQLite 3.50.4
재현 명령: `python run.py observe`

## 1. 한 표에 모아 두면 생기는 불일치

| 시도 | 결과 |
| --- | --- |
| 동일한 정보가 여러 행에 중복된 상태 확인 | 회원가온의 연락처가 예약 3건에 3번 저장됨 |
| 중복된 정보 중 일부만 수정한 결과 | 같은 회원의 연락처가 2가지가 되어 어느 것이 맞는지 알 수 없음 |
| 테이블 분리 후 동일한 정보를 수정한 결과 | 1행만 고쳐도 예약 3건 모두 새 연락처로 보임 |

### 1-1. 중복된 상태

```text
sql> SELECT * FROM flat
member_name | phone | seat_code | start_at
회원가온 | 010-0000-0001 | R-01 | 2026-12-01 10:00
회원가온 | 010-0000-0001 | D-01 | 2026-12-02 14:00
회원가온 | 010-0000-0001 | D-05 | 2026-12-14 10:00
(3행)
```

### 1-2. 일부만 수정

```text
sql> UPDATE flat SET phone = '010-0000-9999' WHERE start_at = '2026-12-01 10:00'
바뀐 행: 1
sql> SELECT DISTINCT member_name, phone FROM flat
member_name | phone
회원가온 | 010-0000-9999
회원가온 | 010-0000-0001
(2행)
```

### 1-3. 회원 표(m)와 예약 표(r)로 나눈 뒤 같은 수정

```text
sql> UPDATE m SET phone = '010-0000-9999' WHERE member_id = 1
바뀐 행: 1
sql> SELECT m.name, m.phone, r.seat_code, r.start_at FROM r JOIN m ON m.member_id = r.member_id
name | phone | seat_code | start_at
회원가온 | 010-0000-9999 | R-01 | 2026-12-01 10:00
회원가온 | 010-0000-9999 | D-01 | 2026-12-02 14:00
회원가온 | 010-0000-9999 | D-05 | 2026-12-14 10:00
(3행)
```

## 2. 제약 위반 거부 기록

외래 키 검사를 켠 상태(`PRAGMA foreign_keys = ON`)의 실제 테이블에서 시도했습니다.

| 제약조건 | 시도한 입력 | 오류 메시지 원문 | 방지한 문제 |
| --- | --- | --- | --- |
| 기본 키 | 이미 있는 회원 번호 1로 새 회원 추가 | `UNIQUE constraint failed: member.member_id` | 번호 하나가 두 사람을 가리켜, 예약이 누구 것인지 모르게 됨 |
| 외래 키 | 없는 회원 번호 999로 예약 추가 | `FOREIGN KEY constraint failed` | 주인 없는 예약이 생김 |
| NOT NULL | 이름을 비운 회원 추가 | `NOT NULL constraint failed: member.name` | 누군지 알 수 없는 회원이 생김 |
| UNIQUE | 이미 쓰는 연락처로 새 회원 추가 | `UNIQUE constraint failed: member.phone` | 같은 사람이 두 번 가입함 |

> SQLite는 기본 키 중복도 `UNIQUE constraint failed`로 알려줍니다. 뒤에 붙은 열 이름(`member.member_id`는 기본 키, `member.phone`은 UNIQUE 열)으로 구분합니다.

### 실행 출력 원문

```text
[기본 키 중복]
sql> INSERT INTO member (member_id, name, phone, joined_on) VALUES (1, '회원새로', '010-0000-0100', '2026-12-10')
IntegrityError: UNIQUE constraint failed: member.member_id

[없는 외래 키 참조]
sql> INSERT INTO reservation (reservation_id, member_id, seat_id, start_at, hours, status) VALUES (99, 999, 1, '2026-12-20 10:00', 1, '예약대기')
IntegrityError: FOREIGN KEY constraint failed

[NOT NULL]
sql> INSERT INTO member (member_id, name, phone, joined_on) VALUES (13, NULL, '010-0000-0013', '2026-12-10')
IntegrityError: NOT NULL constraint failed: member.name

[UNIQUE]
sql> INSERT INTO member (member_id, name, phone, joined_on) VALUES (14, '회원새로', '010-0000-0001', '2026-12-10')
IntegrityError: UNIQUE constraint failed: member.phone
```

## 3. 각 제약조건이 막는 것 (직접 작성)

> ✏️ 아래는 초안입니다. **본인 말로 고쳐 쓴 뒤 이 안내 줄을 지우세요.**

- **기본 키**: 회원마다 하나뿐인 번호를 정해, 누구를 말하는지 헷갈리지 않게 합니다.
- **외래 키**: 예약은 실제로 있는 회원과 좌석에만 연결됩니다.
- **NOT NULL**: 꼭 알아야 하는 칸을 비운 채 저장하지 못하게 합니다.
- **UNIQUE**: 연락처나 쿠폰 번호처럼 겹치면 안 되는 값이 두 번 들어가지 않게 합니다.

## 4. SQLite를 선택한 이유 (직접 작성)

> ✏️ 아래는 초안입니다. **본인 말로 고쳐 쓴 뒤 이 안내 줄을 지우세요.**

- 서버를 따로 설치하지 않아도 파이썬만 있으면 바로 실행할 수 있습니다.
- 데이터베이스가 파일 하나라서 지우고 처음부터 다시 만들기 쉽습니다.
- 스터디카페 한 곳 규모의 데이터를 연습하기에 충분합니다.
- 여러 사람이 동시에 많이 저장하는 서비스가 되면 MySQL이나 PostgreSQL을 검토해야 합니다.

## 5. SQLite 전용 문법

| 사용한 곳 | 내용 | 이유 |
| --- | --- | --- |
| `schema.sql`, `sample_data.sql`, `queries.sql` | `PRAGMA foreign_keys = ON` | SQLite는 외래 키 검사가 꺼진 채 시작함 |
| `schema.sql` | 날짜를 `TEXT`로 저장 | SQLite에는 날짜 전용 타입이 없음 |

그 밖의 조회·수정·삭제문은 공통 SQL 문법만 사용했습니다.
