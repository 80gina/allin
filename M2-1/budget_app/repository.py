"""저장소: JSONL 파일 읽기와 쓰기만 담당한다.

JSONL은 한 줄에 데이터 하나가 들어 있는 형식이라, 파일을 한 줄씩 읽을 수 있다.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Iterable, Iterator

from budget_app.models import AppError, Transaction

DEFAULT_CATEGORIES = ("food", "transport", "rent", "salary", "etc")


def read_jsonl(path: Path) -> Iterator[dict]:
    """한 줄씩 읽어 하나씩 돌려주는 제너레이터. 파일 전체를 메모리에 올리지 않는다."""
    if not path.exists():
        return
    with path.open(encoding="utf-8") as file:
        for number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                raise AppError(f"저장 파일이 손상됐습니다: {path} {number}번째 줄",
                               "그 줄을 고치거나 지운 뒤 다시 실행하세요.") from None
            yield row


def write_jsonl(path: Path, rows: Iterable[dict]) -> None:
    """임시 파일에 모두 쓴 다음 한 번에 바꿔치기한다. 중간에 실패해도 원본은 그대로다."""
    temp = path.with_name(path.name + ".tmp")
    try:
        with temp.open("w", encoding="utf-8", newline="\n") as file:
            for row in rows:
                file.write(json.dumps(row, ensure_ascii=False) + "\n")
            file.flush()
            os.fsync(file.fileno())      # 디스크에 실제로 쓴 뒤에 바꿔치기한다
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


class TransactionRepository:
    """transactions.jsonl"""

    def __init__(self, data_dir: Path) -> None:
        self.path = data_dir / "transactions.jsonl"
        if not self.path.exists():
            self.path.touch()

    def stream(self) -> Iterator[Transaction]:
        """저장된 거래를 하나씩 돌려준다."""
        for row in read_jsonl(self.path):
            try:
                yield Transaction(**row)
            except TypeError:
                raise AppError(f"저장 파일의 항목 형식이 다릅니다: {self.path}",
                               "필드 이름을 확인하세요.") from None

    def next_number(self) -> int:
        """지금까지 가장 큰 번호 + 1."""
        largest = 0
        for item in self.stream():
            largest = max(largest, int(item.id.split("-")[1]))
        return largest + 1

    def append(self, item: Transaction) -> None:
        with self.path.open("a", encoding="utf-8", newline="\n") as file:
            file.write(json.dumps(item.to_dict(), ensure_ascii=False) + "\n")

    def append_many(self, new_items: list[Transaction]) -> None:
        """여러 건을 한꺼번에 넣는다. 모두 들어가거나 하나도 안 들어간다."""
        def rows() -> Iterator[dict]:
            for item in self.stream():
                yield item.to_dict()
            for item in new_items:
                yield item.to_dict()

        write_jsonl(self.path, rows())

    def find(self, transaction_id: str) -> Transaction | None:
        for item in self.stream():
            if item.id == transaction_id:
                return item
        return None

    def replace(self, changed: Transaction) -> None:
        write_jsonl(self.path, ((changed if item.id == changed.id else item).to_dict()
                                for item in self.stream()))

    def remove(self, transaction_id: str) -> None:
        write_jsonl(self.path, (item.to_dict() for item in self.stream() if item.id != transaction_id))


class CategoryStore:
    """categories.jsonl. 파일이 없거나 비어 있으면 기본 카테고리를 만든다."""

    def __init__(self, data_dir: Path) -> None:
        self.path = data_dir / "categories.jsonl"
        if not self.path.exists() or self.path.stat().st_size == 0:
            self.save(list(DEFAULT_CATEGORIES))

    def names(self) -> list[str]:
        return [row["name"] for row in read_jsonl(self.path)]

    def save(self, names: list[str]) -> None:
        write_jsonl(self.path, ({"name": name} for name in names))


class BudgetStore:
    """budgets.jsonl"""

    def __init__(self, data_dir: Path) -> None:
        self.path = data_dir / "budgets.jsonl"
        if not self.path.exists():
            self.path.touch()

    def get(self, month: str) -> int | None:
        for row in read_jsonl(self.path):
            if row["month"] == month:
                return row["amount"]
        return None

    def set(self, month: str, amount: int) -> None:
        budgets = {row["month"]: row["amount"] for row in read_jsonl(self.path)}
        budgets[month] = amount
        write_jsonl(self.path, ({"month": m, "amount": budgets[m]} for m in sorted(budgets)))


class RecurringStore:
    """recurring.jsonl. 매달 반복되는 내역의 규칙."""

    def __init__(self, data_dir: Path) -> None:
        self.path = data_dir / "recurring.jsonl"

    def rules(self) -> list[dict]:
        return list(read_jsonl(self.path))

    def save(self, rules: list[dict]) -> None:
        write_jsonl(self.path, rules)
