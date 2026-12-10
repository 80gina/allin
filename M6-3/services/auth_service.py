"""로그인 확인."""
from sqlalchemy.orm import Session

from auth.security import verify_password
from models import Member
from repositories import member_repository


def authenticate(db: Session, username: str, password: str) -> Member | None:
    member = member_repository.find_by_username(db, username.strip())
    if member and verify_password(password, member.password_hash):
        return member
    return None
