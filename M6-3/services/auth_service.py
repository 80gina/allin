"""로그인 확인."""
import re

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from auth.security import hash_password, verify_password
from models import Member
from repositories import member_repository


def authenticate(db: Session, username: str, password: str) -> Member | None:
    member = member_repository.find_by_username(db, username.strip())
    if member and verify_password(password, member.password_hash):
        return member
    return None


def signup(db: Session, username: str, name: str, password: str) -> tuple[Member | None, list[str]]:
    """(만든 회원, 오류 목록). 비밀번호는 해시로만 저장한다."""
    username, name = username.strip(), name.strip()
    errors = []
    if not re.fullmatch(r"[A-Za-z0-9_]{4,20}", username):
        errors.append("아이디는 영문, 숫자, _ 로 4~20자입니다.")
    elif member_repository.find_by_username(db, username):
        errors.append("이미 쓰는 아이디입니다.")
    if not 1 <= len(name) <= 30:
        errors.append("이름은 1~30자입니다.")
    if len(password) < 8 or len(password.encode()) > 72:
        errors.append("비밀번호는 8자 이상, 72바이트 이하입니다.")
    if errors:
        return None, errors
    try:
        member = Member(username=username, name=name, password_hash=hash_password(password))
        return member_repository.add(db, member), []
    except IntegrityError:          # 거의 동시에 같은 아이디로 가입한 경우
        db.rollback()
        return None, ["이미 쓰는 아이디입니다."]
