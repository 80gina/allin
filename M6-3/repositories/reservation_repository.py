"""예약 데이터 접근."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Reservation


def find_by_id(db: Session, reservation_id: int) -> Reservation | None:
    return db.get(Reservation, reservation_id)


def find_by_member(db: Session, member_id: int, status: str | None = None) -> list[Reservation]:
    query = select(Reservation).where(Reservation.member_id == member_id)
    if status:
        query = query.where(Reservation.status == status)
    return list(db.scalars(query.order_by(Reservation.start_at)))


def add(db: Session, reservation: Reservation) -> Reservation:
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation


def save(db: Session) -> None:
    db.commit()
