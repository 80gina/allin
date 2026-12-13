"""스터디룸 경로. 모두 로그인해야 들어올 수 있다."""
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from auth.dependencies import require_login
from database import get_db
from schemas.room import RoomForm
from services import reservation_service, room_service
from services.errors import RuleError
from web import page, redirect

router = APIRouter(prefix="/rooms", dependencies=[Depends(require_login)])


def room_form(
    name: str = Form(""),
    capacity: str = Form(""),
    hourly_price: str = Form(""),
    description: str = Form(""),
) -> RoomForm:
    return RoomForm(name=name, capacity=capacity, hourly_price=hourly_price, description=description)


def form_page(request: Request, title: str, action: str, form, errors=(), status_code: int = 200):
    return page(request, "room_form.html", status_code=status_code,
                title=title, action=action, form=form, errors=errors)


@router.get("", response_class=HTMLResponse)
def room_list(request: Request, q: str = "", capacity: str = "", price: str = "",
              db: Session = Depends(get_db)):
    """?q=이름이나 설명 & capacity=최소 인원 & price=최대 요금"""
    return page(request, "room_list.html", rooms=room_service.list_rooms(db, q, capacity, price),
                q=q, capacity=capacity, price=price)


@router.get("/new", response_class=HTMLResponse)
def new_form(request: Request):
    return form_page(request, "새 스터디룸 등록", "/rooms/new", RoomForm())


@router.post("/new")
def create(request: Request, form: RoomForm = Depends(room_form), db: Session = Depends(get_db)):
    room_id, errors = room_service.create_room(db, form)
    if errors:
        return form_page(request, "새 스터디룸 등록", "/rooms/new", form, errors, status_code=400)
    return redirect(request, f"/rooms/{room_id}", "룸을 등록했습니다.")


@router.get("/{room_id}", response_class=HTMLResponse)
def detail(request: Request, room_id: int, db: Session = Depends(get_db)):
    return page(request, "room_detail.html", room=room_service.get_room(db, room_id),
                reservations=reservation_service.list_for_room(db, room_id))


@router.get("/{room_id}/edit", response_class=HTMLResponse)
def edit_form(request: Request, room_id: int, db: Session = Depends(get_db)):
    return form_page(request, "스터디룸 수정", f"/rooms/{room_id}/edit", room_service.get_room(db, room_id))


@router.post("/{room_id}/edit")
def update(request: Request, room_id: int, form: RoomForm = Depends(room_form),
           db: Session = Depends(get_db)):
    errors = room_service.update_room(db, room_id, form)
    if errors:
        return form_page(request, "스터디룸 수정", f"/rooms/{room_id}/edit", form, errors, status_code=400)
    return redirect(request, f"/rooms/{room_id}", "룸을 수정했습니다.")


@router.post("/{room_id}/delete")
def delete(request: Request, room_id: int, db: Session = Depends(get_db)):
    try:
        room_service.delete_room(db, room_id)
    except RuleError as error:
        return redirect(request, f"/rooms/{room_id}", str(error))
    return redirect(request, "/rooms", "룸을 삭제했습니다.")
