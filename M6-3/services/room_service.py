"""스터디룸 업무 규칙."""
from sqlalchemy.orm import Session

from models import Room
from models.reservation import CANCELED
from repositories import room_repository
from schemas.room import RoomForm, RoomView
from services.errors import NotFound, RuleError


def _to_number(text: str, label: str, minimum: int, maximum: int, errors: list[str]) -> int:
    try:
        number = int(text.strip())
    except ValueError:
        errors.append(f"{label}은(는) 숫자로 입력해 주세요.")
        return 0
    if not minimum <= number <= maximum:
        errors.append(f"{label}은(는) {minimum:,} 이상 {maximum:,} 이하로 입력해 주세요.")
    return number


def validate(form: RoomForm) -> tuple[dict, list[str]]:
    errors: list[str] = []
    name = form.name.strip()
    if not name:
        errors.append("룸 이름을 입력해 주세요.")
    elif len(name) > 30:
        errors.append("룸 이름은 30자까지 입력할 수 있습니다.")
    values = {
        "name": name,
        "capacity": _to_number(form.capacity, "수용 인원", 1, 100, errors),
        "hourly_price": _to_number(form.hourly_price, "시간당 요금", 0, 1_000_000, errors),
        "description": form.description.strip(),
    }
    return values, errors


def find_room(db: Session, room_id: int) -> Room:
    room = room_repository.find_by_id(db, room_id)
    if room is None:
        raise NotFound
    return room


def _optional_number(text: str) -> int | None:
    text = text.strip()
    return int(text) if text.isascii() and text.isdigit() and len(text) <= 9 else None


def list_rooms(db: Session, keyword: str = "", min_capacity: str = "", max_price: str = "") -> list[RoomView]:
    """빈 칸이거나 숫자가 아닌 조건은 보지 않는다."""
    rooms = room_repository.search(db, keyword.strip(), _optional_number(min_capacity),
                                   _optional_number(max_price))
    return [RoomView.model_validate(room) for room in rooms]


def get_room(db: Session, room_id: int) -> RoomView:
    return RoomView.model_validate(find_room(db, room_id))


def create_room(db: Session, form: RoomForm) -> tuple[int | None, list[str]]:
    values, errors = validate(form)
    if errors:
        return None, errors
    return room_repository.add(db, Room(**values)).id, []


def update_room(db: Session, room_id: int, form: RoomForm) -> list[str]:
    room = find_room(db, room_id)
    values, errors = validate(form)
    if not errors:
        for key, value in values.items():
            setattr(room, key, value)
        room_repository.save(db)
    return errors


def delete_room(db: Session, room_id: int) -> None:
    room = find_room(db, room_id)
    if any(r.status != CANCELED for r in room.reservations):
        raise RuleError("예약대기 또는 예약확정인 예약이 있어 삭제할 수 없습니다.")
    room_repository.delete(db, room)  # 취소된 예약은 cascade로 함께 지워진다
