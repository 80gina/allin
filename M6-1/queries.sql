-- ============================================================
-- 영드림스터디카페 업무 질문과 SQL
--
-- 사용 대상: 스터디카페를 운영하는 사장님과 직원
-- 업무 문제: 예약·결제·이벤트 기록이 흩어져 있어
--            오늘 처리할 일과 어떤 좌석·이벤트가 잘 되는지 알기 어렵다.
--
-- 업무 질문                                          → 어떤 판단에 쓰나
--  1. 아직 확정하지 않은 예약 중 가장 급한 것은?       → 직원이 먼저 연락할 예약
--  2. 가장 비싼 스터디룸 3곳은?                       → 안내문에 소개할 대표 룸
--  3. 확정된 예약은 누가, 어느 좌석을, 언제 쓰나?      → 당일 좌석 배정표
--  4. 예약한 적 있는 회원의 예약 내역은?               → 이용 고객 확인
--  5. 예약이 없는 회원까지 포함하면 회원 명단은?        → 전체 회원 현황
--  6. 스터디룸과 독서실 중 어디서 매출이 더 나오나?     → 좌석을 늘릴 때의 근거
--  7. 어떤 이벤트 미션이 참여가 많고 정답률이 높나?     → 미션 난이도 조정
--  8. 한 번도 예약하지 않은 회원은?                    → 첫 이용 쿠폰을 보낼 대상
--  (수정) 대기 중인 예약을 확정한다.
--  (삭제) 결제 없이 취소된 예약을 지운다.
--
-- 실행 순서: schema.sql → sample_data.sql → queries.sql
-- 공통 SQL 문법만 사용했습니다. 예외는 [SQLite 전용]으로 표시한 PRAGMA 한 줄입니다.
-- ============================================================

-- [SQLite 전용] 외래 키 검사 켜기
PRAGMA foreign_keys = ON;


-- Q1. [일반 조회 1] 아직 확정하지 않은 예약 중 가장 급한 것 5건
--     WHERE로 대기만 고르고, ORDER BY로 빠른 순, LIMIT로 5건
SELECT reservation_id, member_id, seat_id, start_at, hours
FROM reservation
WHERE status = '예약대기'
ORDER BY start_at
LIMIT 5;
-- 실행 결과
--   reservation_id | member_id | seat_id | start_at | hours
--   15 | 8 | 4 | 2026-12-11 14:00 | 2
--   16 | 8 | 7 | 2026-12-12 10:00 | 3
--   17 | 9 | 1 | 2026-12-12 16:00 | 2
--   18 | 9 | 8 | 2026-12-13 09:00 | 4
--   19 | 10 | 2 | 2026-12-13 13:00 | 2
--   (5행)

-- Q2. [일반 조회 2] 가장 비싼 스터디룸 3곳
SELECT seat_code, capacity, hourly_price
FROM seat
WHERE seat_type = '스터디룸'
ORDER BY hourly_price DESC
LIMIT 3;
-- 실행 결과
--   seat_code | capacity | hourly_price
--   R-03 | 8 | 14000
--   R-02 | 6 | 11000
--   R-01 | 4 | 8000
--   (3행)

-- Q3. [INNER JOIN 1] 확정된 예약: 누가, 어느 좌석을, 언제
--     reservation에는 번호만 있으므로 member와 seat를 연결해 이름을 가져옵니다.
SELECT r.start_at, m.name, s.seat_code, s.seat_type, r.hours
FROM reservation AS r
INNER JOIN member AS m ON m.member_id = r.member_id
INNER JOIN seat AS s ON s.seat_id = r.seat_id
WHERE r.status = '예약확정'
ORDER BY r.start_at;
-- 실행 결과
--   start_at | name | seat_code | seat_type | hours
--   2026-12-01 10:00 | 회원가온 | R-01 | 스터디룸 | 2
--   2026-12-02 14:00 | 회원가온 | D-01 | 독서실 | 3
--   2026-12-02 16:00 | 회원나래 | R-02 | 스터디룸 | 2
--   2026-12-03 09:00 | 회원나래 | D-02 | 독서실 | 4
--   2026-12-03 13:00 | 회원다온 | R-03 | 스터디룸 | 3
--   2026-12-04 15:00 | 회원라온 | R-04 | 스터디룸 | 1
--   2026-12-05 09:00 | 회원라온 | D-04 | 독서실 | 5
--   2026-12-05 18:00 | 회원마루 | R-01 | 스터디룸 | 2
--   2026-12-07 10:00 | 회원바다 | R-02 | 스터디룸 | 3
--   2026-12-08 13:00 | 회원바다 | D-01 | 독서실 | 2
--   2026-12-09 19:00 | 회원새별 | R-03 | 스터디룸 | 2
--   2026-12-10 09:00 | 회원새별 | D-02 | 독서실 | 6
--   (12행)

-- Q4. [INNER JOIN 2] 회원과 예약 (예약이 있는 회원만 나옴)
--     Q5와 같은 두 표(member, reservation)를 씁니다. 행 수를 비교합니다.
SELECT m.member_id, m.name, r.reservation_id, r.status
FROM member AS m
INNER JOIN reservation AS r ON r.member_id = m.member_id
ORDER BY m.member_id, r.reservation_id;
-- 실행 결과
--   member_id | name | reservation_id | status
--   1 | 회원가온 | 1 | 예약확정
--   1 | 회원가온 | 2 | 예약확정
--   1 | 회원가온 | 20 | 예약대기
--   2 | 회원나래 | 3 | 예약확정
--   2 | 회원나래 | 4 | 예약확정
--   3 | 회원다온 | 5 | 예약확정
--   3 | 회원다온 | 6 | 예약취소
--   4 | 회원라온 | 7 | 예약확정
--   4 | 회원라온 | 8 | 예약확정
--   5 | 회원마루 | 9 | 예약확정
--   5 | 회원마루 | 10 | 예약취소
--   6 | 회원바다 | 11 | 예약확정
--   6 | 회원바다 | 12 | 예약확정
--   7 | 회원새별 | 13 | 예약확정
--   7 | 회원새별 | 14 | 예약확정
--   8 | 회원아름 | 15 | 예약대기
--   8 | 회원아름 | 16 | 예약대기
--   9 | 회원자람 | 17 | 예약대기
--   9 | 회원자람 | 18 | 예약대기
--   10 | 회원차오 | 19 | 예약대기
--   (20행)

-- Q5. [LEFT JOIN] 회원과 예약 (예약이 없는 회원도 나옴)
--     비교: INNER JOIN은 20행, LEFT JOIN은 22행.
--     늘어난 2행은 예약이 없는 회원하람, 회원해솔이며 예약 칸이 NULL입니다.
SELECT m.member_id, m.name, r.reservation_id, r.status
FROM member AS m
LEFT JOIN reservation AS r ON r.member_id = m.member_id
ORDER BY m.member_id, r.reservation_id;
-- 실행 결과
--   member_id | name | reservation_id | status
--   1 | 회원가온 | 1 | 예약확정
--   1 | 회원가온 | 2 | 예약확정
--   1 | 회원가온 | 20 | 예약대기
--   2 | 회원나래 | 3 | 예약확정
--   2 | 회원나래 | 4 | 예약확정
--   3 | 회원다온 | 5 | 예약확정
--   3 | 회원다온 | 6 | 예약취소
--   4 | 회원라온 | 7 | 예약확정
--   4 | 회원라온 | 8 | 예약확정
--   5 | 회원마루 | 9 | 예약확정
--   5 | 회원마루 | 10 | 예약취소
--   6 | 회원바다 | 11 | 예약확정
--   6 | 회원바다 | 12 | 예약확정
--   7 | 회원새별 | 13 | 예약확정
--   7 | 회원새별 | 14 | 예약확정
--   8 | 회원아름 | 15 | 예약대기
--   8 | 회원아름 | 16 | 예약대기
--   9 | 회원자람 | 17 | 예약대기
--   9 | 회원자람 | 18 | 예약대기
--   10 | 회원차오 | 19 | 예약대기
--   11 | 회원하람 | NULL | NULL
--   12 | 회원해솔 | NULL | NULL
--   (22행)

-- Q6. [집계 1] 좌석 종류별 결제 건수와 매출
--     조인도 쓰지만 '집계' 범주로 셉니다.
SELECT s.seat_type, COUNT(p.payment_id) AS pay_count, SUM(p.amount) AS total_sales
FROM payment AS p
INNER JOIN reservation AS r ON r.reservation_id = p.reservation_id
INNER JOIN seat AS s ON s.seat_id = r.seat_id
GROUP BY s.seat_type
ORDER BY total_sales DESC;
-- 실행 결과
--   seat_type | pay_count | total_sales
--   스터디룸 | 7 | 153500
--   독서실 | 5 | 41000
--   (2행)

-- Q7. [집계 2] 미션별 참여 수와 정답률(%)
--     조인도 쓰지만 '집계' 범주로 셉니다. is_correct가 1/0이라 평균이 곧 정답률입니다.
SELECT mi.mission_id, mi.title, COUNT(pa.participation_id) AS plays,
       ROUND(AVG(pa.is_correct) * 100) AS correct_percent
FROM mission AS mi
INNER JOIN participation AS pa ON pa.mission_id = mi.mission_id
GROUP BY mi.mission_id, mi.title
ORDER BY plays DESC, mi.mission_id;
-- 실행 결과
--   mission_id | title | plays | correct_percent
--   1 | 나이테 사진 맞히기 | 3 | 67.0
--   2 | 숲의 QR 찾기 | 2 | 100.0
--   8 | 시저 암호 해독 | 2 | 50.0
--   3 | 미래의 나무 비추기 | 1 | 0.0
--   4 | 좌석 이름표 찍기 | 1 | 100.0
--   5 | 이용 규칙 QR | 1 | 100.0
--   6 | AI가 만든 그림 고르기 | 1 | 0.0
--   7 | 동네 나무 사진 찍기 | 1 | 100.0
--   9 | 숨은 QR 암호 | 1 | 100.0
--   10 | 분리배출 인증샷 | 1 | 100.0
--   11 | 조용한 구역 찾기 | 1 | 100.0
--   12 | 책 표지 맞히기 | 1 | 100.0
--   (12행)

-- Q8. [서브쿼리] 한 번도 예약하지 않은 회원
--     안쪽 SELECT가 '예약한 적 있는 회원 번호'를 만들고, 바깥에서 거기 없는 회원을 고릅니다.
SELECT member_id, name, joined_on
FROM member
WHERE member_id NOT IN (SELECT member_id FROM reservation)
ORDER BY member_id;
-- 실행 결과
--   member_id | name | joined_on
--   11 | 회원하람 | 2026-11-25
--   12 | 회원해솔 | 2026-12-01
--   (2행)

-- Q9. [UPDATE] 15번 예약을 예약대기 → 예약확정으로 바꿉니다.
UPDATE reservation
SET status = '예약확정'
WHERE reservation_id = 15 AND status = '예약대기';
-- 실행 결과
--   바뀐 행: 1
--   reservation_id | status
--   15 | 예약확정
--   (1행)

-- Q10. [DELETE] 결제 기록이 없는 취소 예약을 지웁니다.
--      결제가 있는 예약은 외래 키 때문에 지울 수 없으므로 조건에서 뺍니다.
DELETE FROM reservation
WHERE status = '예약취소'
  AND reservation_id NOT IN (SELECT reservation_id FROM payment);
-- 실행 결과
--   바뀐 행: 2
--   status | cnt
--   예약대기 | 5
--   예약확정 | 13
--   (2행)
