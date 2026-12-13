"""영드림스터디카페 예약 서비스. 실행: uvicorn main:app"""
import os
import secrets

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.middleware.sessions import SessionMiddleware

import models  # noqa: F401  (표를 만들기 전에 모델을 불러온다)
from auth.dependencies import LoginRequired
from database import Base, engine
from routers import auth_router, reservation_router, room_router
from services.errors import AppError
from services.seed import seed
from web import page, redirect

Base.metadata.create_all(engine)
seed()

app = FastAPI(title="영드림스터디카페 예약")

# 세션 쿠키에 서명하는 비밀 키. 코드에 적지 않고 환경변수에서 읽는다.
# 없으면 실행할 때마다 새로 만든다 (서버를 다시 켜면 다시 로그인해야 한다).
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    max_age=60 * 60,   # 1시간
    same_site="lax",   # 다른 사이트에서 보낸 POST에는 쿠키를 붙이지 않는다
    https_only=os.environ.get("HTTPS_ONLY") == "1",  # 배포(https)에서는 1로 둔다
)

app.include_router(auth_router.router)
app.include_router(room_router.router)
app.include_router(reservation_router.router)


# 실패 상황은 한곳에서 같은 화면(error.html)으로 안내한다.
def error_page(request: Request, status_code: int, title: str, message: str):
    return page(request, "error.html", status_code=status_code, title=title, message=message)


@app.exception_handler(LoginRequired)
def handle_login_required(request: Request, exc: LoginRequired):
    return redirect(request, "/login", "로그인이 필요합니다.")


@app.exception_handler(AppError)
def handle_app_error(request: Request, exc: AppError):
    message = str(exc) or "삭제되었거나, 볼 수 없는 데이터입니다."
    return error_page(request, exc.status_code, exc.title, message)


@app.exception_handler(RequestValidationError)
def handle_bad_input(request: Request, exc: RequestValidationError):
    return error_page(request, 400, "잘못된 요청입니다", "주소나 입력값을 확인해 주세요.")


@app.exception_handler(HTTPException)
def handle_http_error(request: Request, exc: HTTPException):
    if exc.status_code == 404:
        return error_page(request, 404, "페이지를 찾을 수 없습니다", "주소를 확인해 주세요.")
    return error_page(request, exc.status_code, "잘못된 접근입니다", "이 방법으로는 열 수 없는 주소입니다.")


@app.exception_handler(Exception)
def handle_unexpected(request: Request, exc: Exception):
    # 자세한 내용은 서버 로그에만 남고 화면에는 보이지 않는다.
    return error_page(request, 500, "문제가 생겼습니다", "잠시 뒤 다시 시도해 주세요.")
