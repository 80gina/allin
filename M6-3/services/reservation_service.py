"""예약 업무 규칙. 상태 변경은 모두 여기서만 한다.

예약대기 ──결제──▶ 예약확정
   │                  │
   └──취소──▶ 예약취소 ◀──취소──┘
"""
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from models import Member, Payment, Reservation
from models.payment import METHODS
from models.reservation import CANCELED, CONFIRMED, STATUSES, WAITING
from repositories import reservation_repository
from schemas.reservation import ReservationView
from services import room_service
from services.errors import NotFound, RuleError

# 지금 상태에서 갈 수 있는 상태
ALLOWED = {WAITING: {CONFIRMED, CANCELED}, CONFIRMED: {CANCELED}, CANCELED: set()}


def _view(r: Reservation) -> ReservationView:
    return ReservationView(
        id=r.id, room_id=r.room_id, room_name=r.room.name, member_name=r.member.name,
        start_at=r.start_at, hours=r.hours, status=r.status,
        price=r.room.hourly_price * r.hours,
        paid_amount=r.payment.amount if r.payment else None,
        paid_method=r.payment.method if r.payment else None,
    )


def _find_mine(db: Session, user: Member, reservation_id: int) -> Reservation:
    reservation = reservation_repository.find_by_id(db, reservation_id)
    if reservation is None or reservation.member_id != user.id:
        raise NotFound
    return reservation


def _change_status(reservation: Reservation, new_status: str) -> None:
    if new_status not in ALLOWED[reservation.status]:
        raise RuleError(f"{reservation.status} 상태에서는 {new_status}(으)로 바꿀 수 없습니다.")
    reservation.status = new_status


def list_mine(db: Session, user: Member, status: str = "") -> list[ReservationView]:
    status_filter = status if status in STATUSES else None
    return [_view(r) for r in reservation_repository.find_by_member(db, user.id, status_filter)]


def list_for_room(db: Session, room_id: int) -> list[ReservationView]:
    """룸에 잡혀 있는 예약 (취소 제외)."""
    return [_view(r) for r in room_service.find_room(db, room_id).reservations if r.status != CANCELED]


def get_mine(db: Session, user: Member, reservation_id: int) -> ReservationView:
    return _view(_find_mine(db, user, reservation_id))


def create(db: Session, user: Member, room_id: int, start_text: str, hours_text: str) -> int:
    room = room_service.find_room(db, room_id)
    try:
        start = datetime.fromisoformat(start_text)
        hours = int(hours_text)
    except ValueError:
        raise RuleError("시작 시각과 이용 시간을 입력해 주세요.")
    if start.tzinfo is not None or start <= datetime.now():
        raise RuleError("지금보다 뒤의 시각을 선택해 주세요.")
    if not 1 <= hours <= 12:
        raise RuleError("이용 시간은 1시간부터 12시간까지입니다.")
    end = start + timedelta(hours=hours)
    for other in room.reservations:
        if other.status != CANCELED and start < other.start_at + timedelta(hours=other.hours) and other.start_at < end:
            raise RuleError("그 시간에는 이미 예약이 있습니다.")
    reservation = Reservation(member_id=user.id, room_id=room.id, start_at=start, hours=hours)
    return reservation_repository.add(db, reservation).id


def pay(db: Session, user: Member, reservation_id: int, method: str) -> None:
    """모의 결제를 기록하고 예약을 확정한다."""
    reservation = _find_mine(db, user, reservation_id)
    if method not in METHODS:
        raise RuleError("결제 방법을 선택해 주세요.")
    _change_status(reservation, CONFIRMED)
    reservation.payment = Payment(amount=reservation.room.hourly_price * reservation.hours, method=method)
    reservation_repository.save(db)  # 상태 변경과 결제 기록을 한 번에 저장한다


def cancel(db: Session, user: Member, reservation_id: int) -> None:
    reservation = _find_mine(db, user, reservation_id)
    _change_status(reservation, CANCELED)
    reservation_repository.save(db)
