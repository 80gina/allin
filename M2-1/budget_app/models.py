"""데이터 모델과 입력 검증. 파일이나 화면은 여기서 다루지 않는다."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import date

TYPES = ("income", "expense")


class AppError(Exception):
    """사용자에게 보여 줄 오류. 원인(message)과 해결 힌트(hint)를 담는다."""

    def __init__(self, message: str, hint: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint


@dataclass
class Transaction:
    """거래 한 건."""

    id: str
    date: str                 # YYYY-MM-DD
    type: str                 # income 또는 expense
    category: str
    amount: int               # 양의 정수
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def sort_key(self) -> tuple[str, str]:
        """최신순 정렬 기준: 날짜, 같은 날이면 나중에 만든 것."""
        return (self.date, self.id)


@dataclass
class Summary:
    """한 달 요약."""

    month: str
    count: int
    income: int
    expense: int
    top_categories: list[tuple[str, int]]
    budget: int | None

    @property
    def balance(self) -> int:
        return self.income - self.expense


def parse_date(text: str) -> str:
    text = text.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        try:
            date.fromisoformat(text)
            return text
        except ValueError:
            pass
    raise AppError("날짜 형식이 올바르지 않습니다 (YYYY-MM-DD).", "예: 2024-01-15")


def parse_month(text: str) -> str:
    text = text.strip()
    if re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", text):
        return text
    raise AppError("월 형식이 올바르지 않습니다 (YYYY-MM).", "예: 2024-01")


def parse_type(text: str) -> str:
    value = text.strip().lower()
    if value in TYPES:
        return value
    raise AppError(f"타입은 income 또는 expense 만 됩니다: '{text}'", "수입은 income, 지출은 expense")


def parse_amount(text: str) -> int:
    value = text.strip()
    if re.fullmatch(r"[0-9]{1,15}", value) and int(value) > 0:
        return int(value)
    raise AppError(f"금액은 0보다 큰 정수여야 합니다: '{text}'", "예: 15000 (쉼표 없이)")


def parse_tags(text: str) -> list[str]:
    """쉼표로 나눈 태그. 빈 것은 버린다."""
    return [tag.strip() for tag in text.split(",") if tag.strip()]


def parse_category_name(text: str) -> str:
    name = text.strip()
    if name and "," not in name and "|" not in name:
        return name
    raise AppError("카테고리 이름은 비울 수 없고 쉼표나 | 를 쓸 수 없습니다.", "예: food")
