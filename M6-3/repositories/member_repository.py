"""회원 데이터 접근."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Member


def find_by_id(db: Session, member_id: int) -> Member | None:
    return db.get(Member, member_id)


def add(db: Session, member: Member) -> Member:
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def find_by_username(db: Session, username: str) -> Member | None:
    return db.scalar(select(Member).where(Member.username == username))
