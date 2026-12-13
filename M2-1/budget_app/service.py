"""서비스: 가계부의 규칙. 화면 출력은 하지 않고 결과를 돌려준다."""
from __future__ import annotations

import calendar
import csv
import heapq
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterator

from budget_app.models import (AppError, Summary, Transaction, parse_amount, parse_category_name,
                               parse_date, parse_tags, parse_type)
from budget_app.repository import BudgetStore, CategoryStore, RecurringStore, TransactionRepository

CSV_COLUMNS = ["date", "type", "category", "amount", "memo", "tags"]
REQUIRED_COLUMNS = ["date", "type", "category", "amount"]


@dataclass
class Filter:
    """검색 조건. None 인 조건은 보지 않는다."""

    date_from: str | None = None
    date_to: str | None = None
    month: str | None = None
    category: str | None = None
    type: str | None = None
    query: str | None = None
    tag: str | None = None

    def matches(self, item: Transaction) -> bool:
        if self.date_from and item.date < self.date_from:
            return False
        if self.date_to and item.date > self.date_to:
            return False
        if self.month and not item.date.startswith(self.month):
            return False
        if self.category and item.category != self.category:
            return False
        if self.type and item.type != self.type:
            return False
        if self.query and self.query.lower() not in item.memo.lower():
            return False
        if self.tag and self.tag not in item.tags:
            return False
        return True


class BudgetService:
    def __init__(self, data_dir: Path) -> None:
        data_dir.mkdir(parents=True, exist_ok=True)
        self.transactions = TransactionRepository(data_dir)
        self.categories = CategoryStore(data_dir)
        self.budgets = BudgetStore(data_dir)
        self.recurring = RecurringStore(data_dir)
        self.data_dir = data_dir

    # ----- 거래 -----
    def require_category(self, name: str) -> str:
        names = self.categories.names()
        if name.strip() in names:
            return name.strip()
        raise AppError(f"등록되지 않은 카테고리입니다: '{name}'",
                       f"등록된 것: {', '.join(names)} / 새로 만들기: category add")

    def add(self, date: str, type_: str, category: str, amount: int,
            memo: str, tags: list[str]) -> Transaction:
        item = Transaction(self._make_id(self.transactions.next_number()),
                           date, type_, self.require_category(category), amount, memo, tags)
        self.transactions.append(item)
        return item

    def get(self, transaction_id: str) -> Transaction:
        item = self.transactions.find(transaction_id)
        if item is None:
            raise AppError(f"없는 데이터입니다: id={transaction_id}", "list 명령으로 id를 확인하세요.")
        return item

    def update(self, transaction_id: str, changes: dict[str, str]) -> Transaction:
        """바꿀 항목만 담긴 changes 를 검증한 뒤 반영한다."""
        item = self.get(transaction_id)
        if "date" in changes:
            item.date = parse_date(changes["date"])
        if "type" in changes:
            item.type = parse_type(changes["type"])
        if "category" in changes:
            item.category = self.require_category(changes["category"])
        if "amount" in changes:
            item.amount = parse_amount(changes["amount"])
        if "memo" in changes:
            item.memo = changes["memo"]
        if "tags" in changes:
            item.tags = parse_tags(changes["tags"])
        self.transactions.replace(item)
        return item

    def delete(self, transaction_id: str) -> None:
        self.get(transaction_id)
        self.transactions.remove(transaction_id)

    def filtered(self, condition: Filter) -> Iterator[Transaction]:
        """조건에 맞는 거래를 하나씩 돌려주는 제너레이터."""
        for item in self.transactions.stream():
            if condition.matches(item):
                yield item

    def newest(self, condition: Filter, limit: int) -> list[Transaction]:
        """최신순 limit 건. 파일을 흘려 읽으면서 가장 최신 limit 건만 기억한다."""
        return heapq.nlargest(limit, self.filtered(condition), key=lambda item: item.sort_key)

    # ----- 요약과 예산 -----
    def summary(self, month: str, top: int) -> Summary:
        count = income = expense = 0
        by_category: dict[str, int] = {}
        for item in self.filtered(Filter(month=month)):
            count += 1
            if item.type == "income":
                income += item.amount
            else:
                expense += item.amount
                by_category[item.category] = by_category.get(item.category, 0) + item.amount
        ranking = sorted(by_category.items(), key=lambda pair: (-pair[1], pair[0]))[:top]
        return Summary(month, count, income, expense, ranking, self.budgets.get(month))

    # ----- 카테고리 -----
    def add_category(self, name: str) -> str:
        name = parse_category_name(name)
        names = self.categories.names()
        if name in names:
            raise AppError(f"이미 있는 카테고리입니다: {name}", "category list 로 확인하세요.")
        self.categories.save(names + [name])
        return name

    def remove_category(self, name: str) -> None:
        name = self.require_category(name)
        used = sum(1 for _ in self.filtered(Filter(category=name)))
        if used:
            raise AppError(f"사용 중인 카테고리라 삭제할 수 없습니다: {name} ({used}건)",
                           "update 로 그 거래의 카테고리를 바꾼 뒤 삭제하세요.")
        if any(rule["category"] == name for rule in self.recurring.rules()):
            raise AppError(f"반복 내역이 사용하는 카테고리라 삭제할 수 없습니다: {name}",
                           "recurring remove 로 그 규칙을 먼저 지우세요.")
        self.categories.save([n for n in self.categories.names() if n != name])

    # ----- 반복 내역 -----
    def add_recurring(self, day: str, type_: str, category: str, amount: str, memo: str) -> dict:
        if not (day.isdigit() and 1 <= int(day) <= 31):
            raise AppError(f"날짜(일)는 1~31 이어야 합니다: '{day}'", "예: -day 25")
        rules = self.recurring.rules()
        number = max((int(rule["id"].split("-")[1]) for rule in rules), default=0) + 1
        rule = {"id": f"R-{number:03d}", "day": int(day), "type": parse_type(type_),
                "category": self.require_category(category), "amount": parse_amount(amount),
                "memo": memo, "months": []}
        self.recurring.save(rules + [rule])
        return rule

    def remove_recurring(self, rule_id: str) -> None:
        rules = self.recurring.rules()
        kept = [rule for rule in rules if rule["id"] != rule_id]
        if len(kept) == len(rules):
            raise AppError(f"없는 반복 규칙입니다: id={rule_id}", "recurring list 로 id를 확인하세요.")
        self.recurring.save(kept)

    def apply_recurring(self, month: str) -> tuple[list[Transaction], int]:
        """그 달에 아직 만들지 않은 규칙만 거래로 만든다. (만든 거래, 건너뛴 규칙 수)"""
        last_day = calendar.monthrange(int(month[:4]), int(month[5:]))[1]
        number = self.transactions.next_number()
        rules = self.recurring.rules()
        created: list[Transaction] = []
        skipped = 0
        for rule in rules:
            if month in rule["months"]:
                skipped += 1
                continue
            day = min(rule["day"], last_day)     # 31일 규칙은 2월에 말일이 된다
            created.append(Transaction(self._make_id(number), f"{month}-{day:02d}", rule["type"],
                                       rule["category"], rule["amount"], rule["memo"], ["recurring"]))
            rule["months"].append(month)
            number += 1
        if created:
            self.transactions.append_many(created)
            self.recurring.save(rules)
        return created, skipped

    # ----- 백업 -----
    def backup(self) -> tuple[Path, int]:
        """저장 파일을 시각이 붙은 zip 하나로 묶는다."""
        folder = self.data_dir / "backups"
        folder.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        target = folder / f"backup-{stamp}.zip"
        number = 1
        while target.exists():                   # 같은 초에 두 번 실행해도 덮어쓰지 않는다
            number += 1
            target = folder / f"backup-{stamp}-{number}.zip"
        files = sorted(self.data_dir.glob("*.jsonl"))
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, path.name)
        return target, len(files)

    # ----- 가져오기와 내보내기 -----
    def export_csv(self, out: Path, condition: Filter) -> int:
        if out.resolve().parent == self.transactions.path.resolve().parent and out.suffix == ".jsonl":
            raise AppError("저장 파일 위에는 내보낼 수 없습니다.", "예: --out export.csv")
        count = 0
        with out.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(CSV_COLUMNS)
            for item in self.filtered(condition):
                writer.writerow([item.date, item.type, item.category, item.amount,
                                 item.memo, ",".join(item.tags)])
                count += 1
        return count

    def import_csv(self, source: Path) -> tuple[int, list[str]]:
        """(가져온 건수, 건너뛴 줄의 이유 목록)"""
        if not source.is_file():
            raise AppError(f"파일이 없습니다: {source}", "파일 경로를 확인하세요.")
        new_items: list[Transaction] = []
        skipped: list[str] = []
        number = self.transactions.next_number()
        try:
            with source.open(encoding="utf-8-sig", newline="") as file:
                reader = csv.DictReader(file)
                missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
                if missing:
                    raise AppError(f"CSV 헤더에 필수 열이 없습니다: {', '.join(missing)}",
                                   f"첫 줄은 {','.join(CSV_COLUMNS)} 형식이어야 합니다.")
                for row in reader:
                    try:
                        item = Transaction(
                            self._make_id(number),
                            parse_date(row["date"] or ""),
                            parse_type(row["type"] or ""),
                            self.require_category(row["category"] or ""),
                            parse_amount(row["amount"] or ""),
                            row.get("memo") or "",
                            parse_tags(row.get("tags") or ""),
                        )
                    except AppError as error:
                        skipped.append(f"{reader.line_num}번째 줄: {error.message}")
                        continue
                    new_items.append(item)
                    number += 1
        except UnicodeDecodeError:
            raise AppError("CSV 파일이 UTF-8 이 아닙니다.", "UTF-8 로 저장한 뒤 다시 시도하세요.") from None
        if new_items:
            self.transactions.append_many(new_items)
        return len(new_items), skipped

    @staticmethod
    def _make_id(number: int) -> str:
        return f"TX-{number:06d}"
