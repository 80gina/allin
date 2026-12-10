"""스터디룸. 룸 1개는 예약을 여러 개 가진다 (1:N)."""
from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    hourly_price: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")

    # 삭제 정책: 진행 중(예약대기·예약확정)인 예약이 있으면 서비스에서 삭제를 막는다.
    # 취소된 예약만 남았을 때는 룸과 함께 지운다. 없는 룸의 예약은 의미가 없기 때문이다.
    reservations: Mapped[list["Reservation"]] = relationship(
        back_populates="room", cascade="all, delete-orphan", order_by="Reservation.start_at"
    )
