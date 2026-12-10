"""공개 경로: 홈, 로그인, 로그아웃."""
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from auth.dependencies import current_user
from database import get_db
from services import auth_service
from web import page, redirect

router = APIRouter(dependencies=[Depends(current_user)])


@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    return page(request, "home.html")


@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    return page(request, "login.html")


@router.post("/login")
def login(request: Request, username: str = Form(""), password: str = Form(""),
          db: Session = Depends(get_db)):
    member = auth_service.authenticate(db, username, password)
    if member is None:
        return page(request, "login.html", status_code=401, username=username,
                    error="로그인에 실패했습니다. 아이디 또는 비밀번호를 확인해 주세요.")
    request.session.clear()
    request.session["member_id"] = member.id
    return redirect(request, "/rooms", f"{member.name}님, 로그인했습니다.")


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return redirect(request, "/", "로그아웃했습니다.")
