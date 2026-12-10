-- 영드림스터디카페 데이터베이스 (SQLite)
-- 빈 데이터베이스에서 가장 먼저 실행합니다.

-- [SQLite 전용] SQLite는 연결할 때마다 외래 키 검사가 꺼져 있어서 직접 켭니다.
PRAGMA foreign_keys = ON;

-- 날짜와 시각은 'YYYY-MM-DD HH:MM' 모양의 글자(TEXT)로 저장합니다.
-- [SQLite 전용] SQLite에는 날짜 전용 타입이 없습니다. 다른 DB에서는 DATE, TIMESTAMP를 씁니다.

-- ── 예약 영역 ───────────────────────────────

CREATE TABLE member (
    member_id   INTEGER PRIMARY KEY,
    name        TEXT    NOT NULL,
    phone       TEXT    NOT NULL UNIQUE,      -- 같은 연락처로 두 번 가입할 수 없음
    joined_on   TEXT    NOT NULL
);

CREATE TABLE seat (
    seat_id       INTEGER PRIMARY KEY,
    seat_code     TEXT    NOT NULL UNIQUE,    -- 좌석 이름표 (예: R-01)
    seat_type     TEXT    NOT NULL CHECK (seat_type IN ('스터디룸', '독서실')),
    capacity      INTEGER NOT NULL CHECK (capacity > 0),
    hourly_price  INTEGER NOT NULL CHECK (hourly_price >= 0)
);

CREATE TABLE reservation (
    reservation_id  INTEGER PRIMARY KEY,
    member_id       INTEGER NOT NULL REFERENCES member (member_id),
    seat_id         INTEGER NOT NULL REFERENCES seat (seat_id),
    start_at        TEXT    NOT NULL,
    hours           INTEGER NOT NULL CHECK (hours > 0),
    status          TEXT    NOT NULL CHECK (status IN ('예약대기', '예약확정', '예약취소')),
    UNIQUE (seat_id, start_at, member_id)     -- 같은 예약이 두 번 들어가지 않음
);

-- ── 이벤트 영역 ─────────────────────────────

CREATE TABLE event (
    event_id   INTEGER PRIMARY KEY,
    title      TEXT NOT NULL UNIQUE,
    starts_on  TEXT NOT NULL,
    ends_on    TEXT NOT NULL
);

CREATE TABLE mission (
    mission_id    INTEGER PRIMARY KEY,
    event_id      INTEGER NOT NULL REFERENCES event (event_id),
    title         TEXT    NOT NULL,
    mission_type  TEXT    NOT NULL CHECK (mission_type IN ('카메라', '이미지', 'QR', 'AR')),
    points        INTEGER NOT NULL CHECK (points > 0),
    UNIQUE (event_id, title)
);

CREATE TABLE team (
    team_id    INTEGER PRIMARY KEY,
    event_id   INTEGER NOT NULL REFERENCES event (event_id),
    team_name  TEXT    NOT NULL,
    UNIQUE (event_id, team_name)              -- 한 이벤트 안에서 팀 이름은 하나
);

CREATE TABLE participation (
    participation_id  INTEGER PRIMARY KEY,
    member_id         INTEGER NOT NULL REFERENCES member (member_id),
    team_id           INTEGER NOT NULL REFERENCES team (team_id),
    mission_id        INTEGER NOT NULL REFERENCES mission (mission_id),
    is_correct        INTEGER NOT NULL CHECK (is_correct IN (0, 1)),  -- 1 정답, 0 오답
    hints_used        INTEGER NOT NULL CHECK (hints_used >= 0),
    played_at         TEXT    NOT NULL,
    UNIQUE (member_id, mission_id)            -- 한 사람은 같은 미션에 한 번만 참여
);

-- ── 쿠폰과 결제 ─────────────────────────────

CREATE TABLE coupon (
    coupon_id        INTEGER PRIMARY KEY,
    member_id        INTEGER NOT NULL REFERENCES member (member_id),
    event_id         INTEGER NOT NULL REFERENCES event (event_id),
    code             TEXT    NOT NULL UNIQUE,
    discount_amount  INTEGER NOT NULL CHECK (discount_amount > 0)
);

CREATE TABLE payment (
    payment_id      INTEGER PRIMARY KEY,
    reservation_id  INTEGER NOT NULL UNIQUE REFERENCES reservation (reservation_id),  -- 예약 1건에 결제 1건
    coupon_id       INTEGER UNIQUE REFERENCES coupon (coupon_id),                     -- 쿠폰은 한 번만 사용, 없으면 비움
    amount          INTEGER NOT NULL CHECK (amount >= 0),
    method          TEXT    NOT NULL CHECK (method IN ('카드', '현금', '계좌이체')),
    paid_at         TEXT    NOT NULL
);
