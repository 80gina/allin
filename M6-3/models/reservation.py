"""예약. 회원(N:1)과 스터디룸(N:1)을 연결하고, 상태가 바뀐다."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

WAITING = "예약대기"
CONFIRMED = "예약확정"
CANCELED = "예약취소"
STATUSES = (WAITING, CONFIRMED, CANCELED)


class Reservation(Base):
    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), nullable=False)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"), nullable=False)
    start_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    hours: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(10), nullable=False, default=WAITING)

    member: Mapped["Member"] = relationship(back_populates="reservations")
    room: Mapped["Room"] = relationship(back_populates="reservations")
    # 삭제 정책: 예약을 지우면 결제 기록도 함께 지운다. 결제는 예약 없이는 존재할 수 없기 때문이다.
    payment: Mapped["Payment | None"] = relationship(
        back_populates="reservation", cascade="all, delete-orphan"
    )
