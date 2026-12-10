"""영드림스터디카페 예약 서비스. 실행: uvicorn main:app"""
import os
import secrets

from fastapi import FastAPI, Request
from starlette.middleware.sessions import SessionMiddleware

import models  # noqa: F401  (표를 만들기 전에 모델을 불러온다)
from auth.dependencies import LoginRequired
from database import Base, engine
from routers import auth_router, reservation_router, room_router
from services.errors import NotFound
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
)

app.include_router(auth_router.router)
app.include_router(room_router.router)
app.include_router(reservation_router.router)


# 실패 상황은 한곳에서 같은 방식으로 안내한다.
@app.exception_handler(LoginRequired)
def handle_login_required(request: Request, exc: LoginRequired):
    return redirect(request, "/login", "로그인이 필요합니다.")


@app.exception_handler(NotFound)
def handle_not_found(request: Request, exc: NotFound):
    return page(request, "not_found.html", status_code=404)
