"""GitHub 로그인 (OAuth2 Authorization Code Flow). 표준 라이브러리만 쓴다.

환경변수 GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET 이 둘 다 있을 때만 켜진다.
"""
import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from sqlalchemy.orm import Session

from models import Member
from repositories import member_repository
from services.errors import SocialLoginError

AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
TOKEN_URL = "https://github.com/login/oauth/access_token"
USER_URL = "https://api.github.com/user"


def enabled() -> bool:
    return bool(os.environ.get("GITHUB_CLIENT_ID") and os.environ.get("GITHUB_CLIENT_SECRET"))


def authorize_url(state: str, redirect_uri: str) -> str:
    """1단계: 사용자를 GitHub 로 보낼 주소. state 는 돌아온 요청이 내가 보낸 것인지 확인하는 값."""
    query = {"client_id": os.environ["GITHUB_CLIENT_ID"], "redirect_uri": redirect_uri, "state": state}
    return AUTHORIZE_URL + "?" + urlencode(query)


def _request_json(url: str, data: dict | None = None, token: str | None = None) -> dict:
    headers = {"Accept": "application/json", "User-Agent": "studycafe-app"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = urlencode(data).encode() if data else None
    try:
        with urlopen(Request(url, data=body, headers=headers), timeout=10) as response:
            return json.load(response)
    except (OSError, ValueError):
        raise SocialLoginError("GitHub 와 통신하지 못했습니다. 잠시 뒤 다시 시도해 주세요.") from None


def login(db: Session, code: str, redirect_uri: str) -> Member:
    """2단계: code 를 토큰으로 바꾸고, 3단계: 토큰으로 계정을 확인해 회원을 찾거나 만든다."""
    token = _request_json(TOKEN_URL, data={
        "client_id": os.environ["GITHUB_CLIENT_ID"], "client_secret": os.environ["GITHUB_CLIENT_SECRET"],
        "code": code, "redirect_uri": redirect_uri}).get("access_token")
    if not token:
        raise SocialLoginError("GitHub 로그인 확인에 실패했습니다. 다시 시도해 주세요.")
    profile = _request_json(USER_URL, token=token)
    if not profile.get("id"):
        raise SocialLoginError("GitHub 계정 정보를 받지 못했습니다.")
    username = f"github:{profile['id']}"   # ':' 는 회원가입에서 쓸 수 없어 겹치지 않는다
    member = member_repository.find_by_username(db, username)
    if member is None:
        name = (profile.get("name") or profile.get("login") or "GitHub 회원")[:30]
        member = member_repository.add(db, Member(username=username, name=name, password_hash="!"))
    return member
