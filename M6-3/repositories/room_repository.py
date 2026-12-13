"""데이터 접근 담당. DB를 직접 다루는 코드는 여기에만 둔다."""
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from models.room import Room


def search(db: Session, keyword: str = "", min_capacity: int | None = None,
           max_price: int | None = None) -> list[Room]:
    """입력한 조건만 WHERE 에 더하는 동적 쿼리."""
    query = select(Room)
    if keyword:
        query = query.where(or_(Room.name.contains(keyword, autoescape=True),
                                Room.description.contains(keyword, autoescape=True)))
    if min_capacity is not None:
        query = query.where(Room.capacity >= min_capacity)
    if max_price is not None:
        query = query.where(Room.hourly_price <= max_price)
    return list(db.scalars(query.order_by(Room.id)))


def find_by_id(db: Session, room_id: int) -> Room | None:
    return db.get(Room, room_id)


def add(db: Session, room: Room) -> Room:
    db.add(room)
    db.commit()
    db.refresh(room)  # DB가 정해 준 id를 가져온다
    return room


def save(db: Session) -> None:
    """바꾼 값을 DB에 반영한다."""
    db.commit()


def delete(db: Session, room: Room) -> None:
    db.delete(room)
    db.commit()
