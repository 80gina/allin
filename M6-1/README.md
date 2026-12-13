# 영드림스터디카페 데이터베이스

좌석 예약·결제와 퀴즈 이벤트 기록을 관리하는 관계형 데이터베이스입니다. 샘플 데이터는 전부 지어낸 값입니다.

![ERD](erd.png)

## 사용한 데이터베이스

SQLite 3.50.4 (Python 3.14.7에 내장). 선택 이유는 [observations.md](observations.md) 4번에 있습니다.

## 실행 순서

`schema.sql` → `sample_data.sql` → `queries.sql`

한 번에 실행하려면 이 폴더에서 다음 명령을 입력합니다. 기존 `studycafe.db`를 지우고 새로 만듭니다.

```
python run.py
```

중복·불일치 실험과 제약 위반 4가지는 다음 명령으로 다시 볼 수 있습니다.

```
python run.py observe
```

## 파일

| 파일 | 내용 |
| --- | --- |
| `erd.png` | 테이블과 관계 그림 |
| `schema.sql` | 테이블 만들기 |
| `sample_data.sql` | 샘플 데이터 (테이블마다 10행 이상) |
| `queries.sql` | 업무 질문, SQL 10개, 실행 결과 |
| `observations.md` | 불일치 관찰, 제약 위반 기록, DB 선택 이유 |
| `run.py` | SQL 파일을 순서대로 실행하는 도우미 (표준 라이브러리만 사용) |

## 테이블

| 테이블 | 한 행의 뜻 | 연결 |
| --- | --- | --- |
| `member` | 회원 한 명 | |
| `seat` | 좌석 하나 (스터디룸·독서실) | |
| `reservation` | 예약 한 건 | member 1:N, seat 1:N |
| `payment` | 결제 한 건 | reservation 1:0~1, coupon 1:0~1 |
| `event` | 이벤트 하나 | |
| `mission` | 이벤트 안의 퀴즈 미션 | event 1:N |
| `team` | 이벤트에 참여한 팀 | event 1:N |
| `participation` | 회원이 미션을 한 번 푼 기록 | member·team·mission 1:N |
| `coupon` | 발급한 쿠폰 한 장 | member 1:N, event 1:N |

## 테이블을 이렇게 나눈 이유 (직접 작성)

> ✏️ 아래는 초안입니다. **본인 말로 고쳐 쓴 뒤 이 안내 줄을 지우세요.**

- 회원 연락처를 예약마다 적으면 바뀔 때 여러 곳을 고쳐야 해서, 회원 표에 한 번만 저장했습니다.
- 예약했다고 모두 결제하는 것은 아니어서, 예약과 결제를 나눴습니다.
- 이벤트 하나에 미션이 여러 개라서, 이벤트와 미션을 나눴습니다.

## 다른 데이터베이스에서 달라지는 점

| 항목 | SQLite | MySQL / PostgreSQL |
| --- | --- | --- |
| 외래 키 검사 | `PRAGMA foreign_keys = ON` 필요 | 기본으로 검사 (MySQL은 InnoDB) |
| 날짜 | `TEXT`로 저장 | `DATE`, `DATETIME`/`TIMESTAMP` |
| 번호 자동 증가 | `INTEGER PRIMARY KEY` | `AUTO_INCREMENT` / `GENERATED ... AS IDENTITY` |
| 행 수 제한 | `LIMIT` | `LIMIT` (같음) |

## 아직 막지 못하는 것

- 같은 좌석의 예약 시간이 서로 겹치는 것
- 참여 기록의 팀과 미션이 서로 다른 이벤트인 것

이 두 가지는 테이블 제약만으로는 막기 어렵습니다. 이후 6-3에서 프로그램 코드로 검사할 수 있습니다.

## 보너스 과제

인덱스 전후 실행 계획, 조인과 서브쿼리 비교: [bonus.md](bonus.md) (`python bonus.py`)

## 발표 자료

- 발표자료: [docs/발표자료.md](docs/발표자료.md)
- 시연 시나리오: [docs/시연시나리오.md](docs/시연시나리오.md)
