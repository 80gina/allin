"""처음 실행할 때 테스트 계정과 예시 룸을 넣는다. 모두 가상의 값이다."""
from sqlalchemy import select

from auth.security import hash_password
from database import SessionLocal
from models import Member, Room


def seed() -> None:
    with SessionLocal() as db:
        if db.scalar(select(Member).limit(1)) is None:
            db.add_all([
                Member(username="user1", name="회원가온", password_hash=hash_password("study1234")),
                Member(username="user2", name="회원나래", password_hash=hash_password("study1234")),
            ])
        if db.scalar(select(Room).limit(1)) is None:
            db.add_all([
                Room(name="R-01 소모임룸", capacity=4, hourly_price=8000, description="화이트보드가 있는 4인실"),
                Room(name="R-02 회의룸", capacity=6, hourly_price=11000, description="모니터가 있는 6인실"),
            ])
        db.commit()
