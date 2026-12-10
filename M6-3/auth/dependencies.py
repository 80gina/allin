"""인증(누구인지)과 인가(들어갈 수 있는지). 라우터에서 Depends로 쓴다."""
from fastapi import Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from models import Member
from repositories import member_repository


class LoginRequired(Exception):
    """로그인이 필요한 곳에 로그인하지 않고 들어왔다."""


def current_user(request: Request, db: Session = Depends(get_db)) -> Member | None:
    """인증: 세션 쿠키에 담긴 회원 번호로 회원을 찾는다. 없으면 None."""
    member_id = request.session.get("member_id")
    member = member_repository.find_by_id(db, member_id) if member_id else None
    request.state.user = member  # 화면(base.html)에서 로그인 상태를 알 수 있게 담아 둔다
    return member


def require_login(user: Member | None = Depends(current_user)) -> Member:
    """인가: 로그인하지 않았으면 막는다. main.py가 로그인 화면으로 보낸다."""
    if user is None:
        raise LoginRequired
    return user
