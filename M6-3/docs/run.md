# 실행 확인 기록

실행 환경: Windows 11, Python 3.14.7. 실행 중인 서버(localhost:8003)에 요청을 보내 상태 코드와 database.db 내용을 확인한 출력 원문입니다.

```text
== 1. 비로그인 접근
GET / -> 200
   확인: 홈은 공개, 로그인 버튼만 보임
GET /rooms -> 303  Location: /login
   확인: 로그인 화면으로 보냄
GET /rooms/1 -> 303  Location: /login
   확인: 로그인 화면으로 보냄
GET /rooms/new -> 303  Location: /login
   확인: 로그인 화면으로 보냄
GET /mypage -> 303  Location: /login
   확인: 로그인 화면으로 보냄
GET /reservations/1 -> 303  Location: /login
   확인: 로그인 화면으로 보냄
POST /rooms/1/delete -> 303  Location: /login
   확인: 로그인 화면으로 보냄
POST /rooms/1/reservations -> 303  Location: /login
   확인: 로그인 화면으로 보냄
POST /reservations/1/cancel -> 303  Location: /login
   확인: 로그인 화면으로 보냄
   확인: 비로그인 삭제 요청은 처리되지 않음
== 2. 로그인
POST /login -> 401
   확인: 틀린 비밀번호는 실패 안내
POST /login -> 303  Location: /rooms
   확인: 로그인 성공
   확인: 로그인 후 화면이 달라짐
   확인: 비밀번호는 해시로 저장
== 3. 예약 생성과 조회
POST /rooms/1/reservations -> 303  Location: /reservations/1
   확인: 예약 신청
   확인: 상세에 룸·회원 정보(연관관계)
GET /mypage -> 200
   확인: 회원 화면에 내 예약 목록
GET /rooms/1 -> 200
   확인: 룸 화면에 예약 목록
POST /rooms/1/reservations -> 303  Location: /rooms/1
   확인: 이미 예약이 있습니다 안내
POST /rooms/1/reservations -> 303  Location: /rooms/1
   확인: 지금보다 뒤 안내
POST /rooms/1/reservations -> 303  Location: /rooms/1
   확인: 1시간부터 12시간 안내
   확인: 거절된 예약은 저장 안 됨
== 4. 다른 회원의 접근
POST /login -> 303  Location: /rooms
GET /reservations/1 -> 404
   확인: 남의 예약은 볼 수도 바꿀 수도 없음
POST /reservations/1/cancel -> 404
   확인: 남의 예약은 볼 수도 바꿀 수도 없음
== 5. 상태 변경
   DB: [('예약대기', None, None)]
POST /reservations/1/pay -> 303  Location: /reservations/1
   DB: [('예약확정', 16000, '카드')]
   확인: 예약대기 → 예약확정, 결제 기록
POST /reservations/1/pay -> 303  Location: /reservations/1
   확인: 확정된 예약은 다시 결제 불가
POST /rooms/1/delete -> 303  Location: /rooms/1
   확인: 진행 중 예약이 있는 룸은 삭제 불가
POST /reservations/1/cancel -> 303  Location: /reservations/1
   확인: 예약확정 → 예약취소
   DB: [('예약취소', 16000, '카드')]
POST /reservations/1/pay -> 303  Location: /reservations/1
   확인: 취소된 예약은 되살릴 수 없음
GET /mypage?status=예약취소 -> 200
   확인: 상태 필터: 취소에 보임
GET /mypage?status=예약확정 -> 200
   확인: 상태 필터: 확정에는 없음
== 6. 룸 삭제와 cascade
POST /rooms/new -> 303  Location: /rooms/3
POST /rooms/3/reservations -> 303  Location: /reservations/2
POST /reservations/2/pay -> 303  Location: /reservations/2
POST /reservations/2/cancel -> 303  Location: /reservations/2
POST /rooms/3/delete -> 303  Location: /rooms
   확인: 취소된 예약만 있으면 삭제
   확인: 예약과 결제도 함께 삭제(cascade)
GET /rooms/3 -> 404
   확인: 없는 데이터 안내
== 7. 로그아웃
POST /logout -> 303  Location: /
   확인: 로그아웃
GET /mypage -> 303  Location: /login
   확인: 로그아웃 후에는 다시 차단
모두 통과
```
