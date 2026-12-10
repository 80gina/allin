"""화면에 보여 줄 예약."""
from datetime import datetime

from pydantic import BaseModel


class ReservationView(BaseModel):
    id: int
    room_id: int
    room_name: str      # 연관관계: reservation.room.name
    member_name: str    # 연관관계: reservation.member.name
    start_at: datetime
    hours: int
    status: str
    price: int
    paid_amount: int | None   # 연관관계: reservation.payment
    paid_method: str | None
