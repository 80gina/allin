"""공개 경로: 홈, 로그인, 로그아웃, 회원가입, GitHub 로그인."""
import os
import secrets

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from auth.dependencies import current_user
from database import get_db
from models import Member
from services import auth_service, social_service
from services.errors import NotFound, SocialLoginError
from web import page, redirect

router = APIRouter(dependencies=[Depends(current_user)])


def start_session(request: Request, member: Member) -> RedirectResponse:
    request.session.clear()
    request.session["member_id"] = member.id
    return redirect(request, "/rooms", f"{member.name}님, 로그인했습니다.")


def login_page(request: Request, **context):
    return page(request, "login.html", github=social_service.enabled(), **context)


@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    return page(request, "home.html")


@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    return login_page(request)


@router.post("/login")
def login(request: Request, username: str = Form(""), password: str = Form(""),
          db: Session = Depends(get_db)):
    member = auth_service.authenticate(db, username, password)
    if member is None:
        return login_page(request, status_code=401, username=username,
                          error="로그인에 실패했습니다. 아이디 또는 비밀번호를 확인해 주세요.")
    return start_session(request, member)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return redirect(request, "/", "로그아웃했습니다.")


@router.get("/signup", response_class=HTMLResponse)
def signup_form(request: Request):
    return page(request, "signup.html", errors=[], username="", display_name="")


@router.post("/signup")
def signup(request: Request, username: str = Form(""), name: str = Form(""),
           password: str = Form(""), db: Session = Depends(get_db)):
    member, errors = auth_service.signup(db, username, name, password)
    if errors:
        return page(request, "signup.html", status_code=400, errors=errors, username=username, display_name=name)
    return start_session(request, member)


def callback_uri(request: Request) -> str:
    # 배포 환경에서는 BASE_URL(예: https://이름.onrender.com)을 정해 둔다.
    base = os.environ.get("BASE_URL") or str(request.base_url)
    return base.rstrip("/") + "/auth/github/callback"


@router.get("/auth/github")
def github_start(request: Request):
    if not social_service.enabled():
        raise NotFound
    state = secrets.token_urlsafe(24)
    request.session["oauth_state"] = state
    return RedirectResponse(social_service.authorize_url(state, callback_uri(request)), status_code=303)


@router.get("/auth/github/callback")
def github_callback(request: Request, code: str = "", state: str = "", db: Session = Depends(get_db)):
    if not social_service.enabled():
        raise NotFound
    expected = request.session.pop("oauth_state", None)
    if not code or not expected or not secrets.compare_digest(state.encode(), expected.encode()):
        raise SocialLoginError("로그인 요청이 확인되지 않았습니다. 처음부터 다시 시도해 주세요.")
    return start_session(request, social_service.login(db, code, callback_uri(request)))
