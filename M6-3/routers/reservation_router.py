"""예약 경로. 모두 로그인해야 들어올 수 있고, 자기 예약만 볼 수 있다."""
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from auth.dependencies import require_login
from database import get_db
from models import Member
from models.payment import METHODS
from models.reservation import STATUSES
from services import reservation_service
from services.errors import RuleError
from web import page, redirect

router = APIRouter(dependencies=[Depends(require_login)])


@router.get("/mypage", response_class=HTMLResponse)
def mypage(request: Request, status: str = "", user: Member = Depends(require_login),
           db: Session = Depends(get_db)):
    """회원 화면: 내 정보와 내 예약 목록. ?status= 로 상태별로 거른다."""
    return page(request, "mypage.html", selected=status, statuses=STATUSES,
                reservations=reservation_service.list_mine(db, user, status))


@router.post("/rooms/{room_id}/reservations")
def create(request: Request, room_id: int, start_at: str = Form(""), hours: str = Form(""),
           user: Member = Depends(require_login), db: Session = Depends(get_db)):
    try:
        reservation_id = reservation_service.create(db, user, room_id, start_at, hours)
    except RuleError as error:
        return redirect(request, f"/rooms/{room_id}", str(error))
    return redirect(request, f"/reservations/{reservation_id}", "예약을 신청했습니다. 결제하면 확정됩니다.")


@router.get("/reservations/{reservation_id}", response_class=HTMLResponse)
def detail(request: Request, reservation_id: int, user: Member = Depends(require_login),
           db: Session = Depends(get_db)):
    return page(request, "reservation_detail.html", methods=METHODS,
                r=reservation_service.get_mine(db, user, reservation_id))


@router.post("/reservations/{reservation_id}/pay")
def pay(request: Request, reservation_id: int, method: str = Form(""),
        user: Member = Depends(require_login), db: Session = Depends(get_db)):
    try:
        reservation_service.pay(db, user, reservation_id, method)
        message = "결제(모의)를 마치고 예약을 확정했습니다."
    except RuleError as error:
        message = str(error)
    return redirect(request, f"/reservations/{reservation_id}", message)


@router.post("/reservations/{reservation_id}/cancel")
def cancel(request: Request, reservation_id: int, user: Member = Depends(require_login),
           db: Session = Depends(get_db)):
    try:
        reservation_service.cancel(db, user, reservation_id)
        message = "예약을 취소했습니다."
    except RuleError as error:
        message = str(error)
    return redirect(request, f"/reservations/{reservation_id}", message)
