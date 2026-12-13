"""6-1 보너스 실행: 인덱스 전후의 실행 계획, 조인과 서브쿼리 비교. 실행: python bonus.py"""
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent

LOOKUP = "SELECT reservation_id, start_at, hours FROM reservation WHERE member_id = 3 ORDER BY start_at"
INDEX = "CREATE INDEX idx_reservation_member ON reservation (member_id, start_at)"
JOIN = """SELECT DISTINCT m.member_id, m.name
FROM member AS m
INNER JOIN reservation AS r ON r.member_id = m.member_id
INNER JOIN payment AS p ON p.reservation_id = r.reservation_id
ORDER BY m.member_id"""
SUBQUERY = """SELECT m.member_id, m.name
FROM member AS m
WHERE EXISTS (SELECT 1 FROM reservation AS r
              INNER JOIN payment AS p ON p.reservation_id = r.reservation_id
              WHERE r.member_id = m.member_id)
ORDER BY m.member_id"""


def fresh():
    con = sqlite3.connect(":memory:", isolation_level=None)
    for name in ("schema.sql", "sample_data.sql"):
        con.executescript((HERE / name).read_text(encoding="utf-8"))
    return con


def plan(con, sql):
    for row in con.execute("EXPLAIN QUERY PLAN " + sql):
        print("  " + row[3])


def main():
    con = fresh()
    print(f"SQLite {sqlite3.sqlite_version}")
    print("\n== 1. 인덱스 추가 전\nsql> " + LOOKUP)
    plan(con, LOOKUP)
    before = con.execute(LOOKUP).fetchall()
    print(f"\nsql> {INDEX}")
    con.execute(INDEX)
    print("\n== 1. 인덱스 추가 후")
    plan(con, LOOKUP)
    print(f"  결과 {len(before)}행, 추가 전후 같음: {before == con.execute(LOOKUP).fetchall()}")

    con = fresh()
    results = []
    for label, sql in (("조인", JOIN), ("서브쿼리", SUBQUERY)):
        print(f"\n== 2. {label}\n{sql}")
        plan(con, sql)
        rows = con.execute(sql).fetchall()
        results.append(rows)
        print(f"  결과 {len(rows)}행: {', '.join(name for _, name in rows)}")
    print(f"\n두 방식의 결과가 같음: {results[0] == results[1]}")


if __name__ == "__main__":
    main()
