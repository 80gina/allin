# 영드림스터디카페 예약 서비스

로그인한 회원이 스터디룸을 예약하고, 결제(모의)해서 확정하거나 취소하는 웹 서비스입니다.
미션 6-2의 스터디룸 관리 앱을 확장했습니다.

## 발표 자료

- [발표자료](docs/발표자료.md): 배포 사이트 비교, 적용 위치, 작동 영상, 기능별 이유
- [시연 시나리오](docs/시연시나리오.md): 약 10분 발표 순서

## 버전

| 항목 | 버전 |
| --- | --- |
| Python | 3.14.7 (3.10 이상) |
| fastapi | 0.166.0 |
| uvicorn | 0.56.0 |
| sqlalchemy | 2.1.10 |
| jinja2 | 3.1.6 |
| python-multipart | 0.0.34 |
| itsdangerous | 2.2.0 |
| bcrypt | 5.1.0 |

## 실행 방법 (Windows PowerShell)

이 폴더에서 순서대로 실행합니다.

1. 가상환경 만들기

```powershell
python -m venv .venv
```

2. 패키지 설치

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```

3. 서버 실행

```powershell
.venv\Scripts\python -m uvicorn main:app --port 8000
```

브라우저에서 http://localhost:8000 을 엽니다. 종료는 `Ctrl+C`입니다.
처음 실행하면 `database.db`가 생기고 테스트 계정과 예시 룸 2개가 들어갑니다.

## 테스트 계정

연습용 가상 계정입니다. DB에는 비밀번호가 해시로 저장됩니다.

| 아이디 | 비밀번호 | 이름 |
| --- | --- | --- |
| user1 | study1234 | 회원가온 |
| user2 | study1234 | 회원나래 |

## 공개 경로와 보호 경로

| 경로 | 구분 | 로그인하지 않고 접근하면 |
| --- | --- | --- |
| `/` | 공개 | 그대로 보임 |
| `/login` | 공개 | 그대로 보임 |
| `/logout` | 공개 | 홈으로 이동 |
| `/signup`, `/auth/github`, `/auth/github/callback` | 공개 | 그대로 동작 |
| `/rooms`, `/rooms/**` | 보호 | `/login`으로 이동 |
| `/reservations/**` | 보호 | `/login`으로 이동 |
| `/mypage` | 보호 | `/login`으로 이동 |

로그인했더라도 다른 회원의 예약은 볼 수 없고 바꿀 수 없습니다("찾을 수 없습니다" 화면).

## 주요 기능 경로

| 방식 | 경로 | 하는 일 |
| --- | --- | --- |
| GET, POST | `/login` | 로그인 |
| POST | `/logout` | 로그아웃 |
| GET, POST | `/signup` | 회원가입 |
| GET | `/auth/github`, `/auth/github/callback` | GitHub 로그인 (환경변수가 있을 때) |
| GET | `/rooms` | 룸 목록 (`?q=회의&capacity=6&price=11000`으로 검색) |
| GET, POST | `/rooms/new` | 룸 등록 |
| GET | `/rooms/{번호}` | 룸 상세와 그 룸의 예약 목록 |
| GET, POST | `/rooms/{번호}/edit` | 룸 수정 |
| POST | `/rooms/{번호}/delete` | 룸 삭제 |
| POST | `/rooms/{번호}/reservations` | 예약 신청 |
| GET | `/mypage` | 내 예약 목록 (`?status=예약확정`으로 거르기) |
| GET | `/reservations/{번호}` | 예약 상세 |
| POST | `/reservations/{번호}/pay` | 결제(모의)하고 확정 |
| POST | `/reservations/{번호}/cancel` | 예약 취소 |

## 따라 해 보기

1. user1로 로그인합니다.
2. 룸을 골라 시각과 이용 시간을 넣고 **예약 신청**을 누릅니다. 상태는 `예약대기`입니다.
3. **결제하고 확정**을 누르면 `예약확정`이 됩니다.
4. **예약 취소**를 누르면 `예약취소`가 됩니다.
5. **내 예약**에서 결과를 확인합니다.

## 상태 변경

```
예약대기 ──결제──▶ 예약확정
   │                  │
   └──취소──▶ 예약취소 ◀──취소──┘
```

취소된 예약은 되돌릴 수 없습니다. 이 규칙은 `services/reservation_service.py` 한곳에 있습니다.

## 모델과 연관관계

| 관계 | 의미 | 부모를 지우면 |
| --- | --- | --- |
| Member 1 : N Reservation | 회원 한 명이 예약 여러 개 | 예약도 삭제 |
| Room 1 : N Reservation | 룸 하나에 예약 여러 개 | 진행 중 예약이 있으면 삭제 막음. 취소된 예약만 있으면 함께 삭제 |
| Reservation 1 : 1 Payment | 예약 하나에 결제 최대 하나 | 결제도 삭제 |

모두 `relationship` + `back_populates` 양방향이고, 삭제 정책의 이유는 `models/` 주석에 있습니다.

## 인증 방식: 세션을 고른 이유

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요.

화면을 서버에서 만드는 웹사이트라서 브라우저가 쿠키를 자동으로 보내 주는 세션 방식이 간단했습니다.
JWT는 토큰을 보관하고 매번 실어 보내는 처리를 따로 만들어야 하고, 주로 앱이나 API 서버에서 이점이 큽니다.
로그아웃하면 그 브라우저의 세션은 바로 비워집니다. 다만 서명된 쿠키 방식이라, 미리 복사해 둔 쿠키는 로그아웃해도 만료(1시간) 전까지 쓸 수 있습니다. 이를 막으려면 세션을 서버에 저장해야 합니다.

여기서 쓰는 세션은 로그인 정보(회원 번호)를 **서명된 쿠키**에 담습니다. 내용을 몰래 바꾸면 서명이 맞지 않아 무시됩니다.
서명 키는 환경변수 `SECRET_KEY`에서 읽고, 없으면 실행할 때마다 새로 만듭니다.

## 구조

```
main.py          앱 시작, 세션 설정, 공통 오류 안내
web.py           화면 만들기 공통 도구
database.py      SQLite 연결, 세션(get_db)
auth/            인증(current_user)·인가(require_login), 비밀번호 해시
routers/         요청을 받아 화면을 돌려줌
services/        업무 규칙, 상태 변경
repositories/    DB에서 읽고 쓰기
models/          Member, Room, Reservation, Payment
schemas/         화면에 넘기는 객체
templates/       HTML 화면
```

로그인 확인 흐름: `요청 → require_login(Depends) → current_user가 세션에서 회원 찾기 → 없으면 LoginRequired → main.py가 /login으로 보냄`

## 알려진 한계

- 역할 구분이 없어 로그인한 회원은 누구나 룸을 등록·수정·삭제할 수 있습니다(과제 범위 밖).
- 결제는 기록만 하는 모의 결제입니다. 취소해도 환불 처리는 없습니다.
- 누구나 회원가입할 수 있으므로, 공개 배포하면 모르는 사람도 룸을 바꿀 수 있습니다.
- 로그인 시도 횟수 제한은 없습니다.

## 보너스 과제

전역 예외 처리, 룸 검색, GitHub 로그인, 회원가입, 배포 방법: [docs/bonus.md](docs/bonus.md)
