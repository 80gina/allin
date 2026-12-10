"""회원. 회원 1명은 예약을 여러 개 가진다 (1:N)."""
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(100), nullable=False)  # 비밀번호 원문은 저장하지 않는다

    # 삭제 정책: 회원을 지우면 그 회원의 예약도 함께 지운다.
    # 이유: 주인이 없는 예약은 누구도 확인하거나 취소할 수 없기 때문이다.
    reservations: Mapped[list["Reservation"]] = relationship(
        back_populates="member", cascade="all, delete-orphan"
    )
