"""빈 데이터베이스를 새로 만들어 SQL 파일을 순서대로 실행하고 결과를 출력한다.

사용법:
    python run.py            schema.sql → sample_data.sql → queries.sql
    python run.py observe    중복·불일치 실험과 제약 위반 4가지
"""
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE / "studycafe.db"


def statements(text):
    """SQL 파일을 문장 단위로 나눈다."""
    buffer = ""
    for line in text.splitlines(keepends=True):
        buffer += line
        if sqlite3.complete_statement(buffer):
            yield buffer.strip()
            buffer = ""


def code_of(statement):
    """주석을 뺀 SQL 본문만 돌려준다."""
    lines = [l for l in statement.splitlines() if l.strip() and not l.strip().startswith("--")]
    return "\n".join(lines)


def table(cursor):
    """SELECT 결과를 글자 표로 만든다."""
    header = [d[0] for d in cursor.description]
    rows = [["NULL" if v is None else str(v) for v in row] for row in cursor.fetchall()]
    lines = [" | ".join(header)]
    lines += [" | ".join(row) for row in rows]
    lines.append(f"({len(rows)}행)")
    return "\n".join(lines)


def build():
    """DB 파일을 지우고 스키마와 샘플 데이터를 넣는다."""
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB, isolation_level=None)  # 문장마다 바로 저장
    for name in ("schema.sql", "sample_data.sql"):
        con.executescript((HERE / name).read_text(encoding="utf-8"))
    return con


def run_queries():
    con = build()
    print("schema.sql, sample_data.sql 실행 완료")
    names = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
    for name in names:
        count = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        print(f"  {name}: {count}행")

    number = 0
    for statement in statements((HERE / "queries.sql").read_text(encoding="utf-8")):
        code = code_of(statement)
        cursor = con.execute(code)
        if code.upper().startswith("PRAGMA"):
            continue
        number += 1
        print(f"\n== Q{number}")
        if cursor.description:
            print(table(cursor))
        else:
            print(f"바뀐 행: {cursor.rowcount}")
            if number == 9:
                print(table(con.execute(
                    "SELECT reservation_id, status FROM reservation WHERE reservation_id = 15")))
            if number == 10:
                print(table(con.execute(
                    "SELECT status, COUNT(*) AS cnt FROM reservation GROUP BY status ORDER BY status")))
    con.close()


def show(con, sql):
    print(f"sql> {sql}")
    cursor = con.execute(sql)
    if cursor.description:
        print(table(cursor))
    elif cursor.rowcount >= 0 and sql.split()[0] in ("UPDATE", "INSERT", "DELETE"):
        print(f"바뀐 행: {cursor.rowcount}")


def observe():
    print("### 1. 한 표에 모아 둔 경우")
    flat = sqlite3.connect(":memory:", isolation_level=None)
    flat.execute("CREATE TABLE flat (member_name TEXT, phone TEXT, seat_code TEXT, start_at TEXT)")
    flat.execute("""INSERT INTO flat VALUES
        ('회원가온', '010-0000-0001', 'R-01', '2026-12-01 10:00'),
        ('회원가온', '010-0000-0001', 'D-01', '2026-12-02 14:00'),
        ('회원가온', '010-0000-0001', 'D-05', '2026-12-14 10:00')""")
    show(flat, "SELECT * FROM flat")
    print("\n### 2. 연락처가 바뀌었는데 한 행만 고친 경우")
    show(flat, "UPDATE flat SET phone = '010-0000-9999' WHERE start_at = '2026-12-01 10:00'")
    show(flat, "SELECT DISTINCT member_name, phone FROM flat")

    print("\n### 3. 회원 표와 예약 표로 나눈 경우")
    split = sqlite3.connect(":memory:", isolation_level=None)
    split.execute("CREATE TABLE m (member_id INTEGER PRIMARY KEY, name TEXT, phone TEXT)")
    split.execute("CREATE TABLE r (member_id INTEGER REFERENCES m, seat_code TEXT, start_at TEXT)")
    split.execute("INSERT INTO m VALUES (1, '회원가온', '010-0000-0001')")
    split.execute("""INSERT INTO r VALUES (1, 'R-01', '2026-12-01 10:00'),
        (1, 'D-01', '2026-12-02 14:00'), (1, 'D-05', '2026-12-14 10:00')""")
    show(split, "UPDATE m SET phone = '010-0000-9999' WHERE member_id = 1")
    show(split, "SELECT m.name, m.phone, r.seat_code, r.start_at FROM r JOIN m ON m.member_id = r.member_id")

    print("\n### 4. 제약 위반 4가지")
    con = build()
    attempts = [
        ("기본 키 중복",
         "INSERT INTO member (member_id, name, phone, joined_on) VALUES (1, '회원새로', '010-0000-0100', '2026-12-10')"),
        ("없는 외래 키 참조",
         "INSERT INTO reservation (reservation_id, member_id, seat_id, start_at, hours, status) VALUES (99, 999, 1, '2026-12-20 10:00', 1, '예약대기')"),
        ("NOT NULL",
         "INSERT INTO member (member_id, name, phone, joined_on) VALUES (13, NULL, '010-0000-0013', '2026-12-10')"),
        ("UNIQUE",
         "INSERT INTO member (member_id, name, phone, joined_on) VALUES (14, '회원새로', '010-0000-0001', '2026-12-10')"),
    ]
    for label, sql in attempts:
        print(f"\n[{label}]\nsql> {sql}")
        try:
            con.execute(sql)
            print("거부되지 않음")
        except sqlite3.IntegrityError as error:
            print(f"IntegrityError: {error}")
    con.close()


if __name__ == "__main__":
    observe() if sys.argv[1:] == ["observe"] else run_queries()
