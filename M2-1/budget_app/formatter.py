"""목록을 열이 맞는 표로 만든다. 한글은 화면에서 두 칸을 차지하므로 폭을 따로 센다."""
from __future__ import annotations

from unicodedata import east_asian_width

from budget_app.models import Transaction


def width(text: str) -> int:
    return sum(2 if east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def pad(text: str, size: int, right: bool = False) -> str:
    space = " " * (size - width(text))
    return space + text if right else text + space


def cells(item: Transaction) -> list[str]:
    memo = item.memo + "".join(f" #{tag}" for tag in item.tags)
    return [item.id, item.date, item.type, item.category, str(item.amount), memo.strip()]


def table(items: list[Transaction]) -> list[str]:
    """열마다 가장 긴 글자에 폭을 맞춘다. 금액(5번째 열)은 오른쪽에 맞춘다."""
    rows = [cells(item) for item in items]
    sizes = [max(width(row[i]) for row in rows) for i in range(5)]
    return [" | ".join([pad(row[i], sizes[i], right=i == 4) for i in range(5)] + [row[5]]).rstrip()
            for row in rows]
