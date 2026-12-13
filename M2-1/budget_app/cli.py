"""화면: 명령과 옵션을 읽고, 서비스를 부르고, 결과를 출력한다."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Callable, TypeVar

from budget_app.decorators import handle_errors, measure_time, show_error
from budget_app.formatter import table
from budget_app.models import (AppError, Transaction, parse_amount, parse_date, parse_month,
                               parse_tags, parse_type)
from budget_app.service import BudgetService, Filter

T = TypeVar("T")
DEFAULT_LIMIT = 10
SEARCH_LIMIT = 50


class Parser(argparse.ArgumentParser):
    """-help 를 지원하고, 사용법 오류도 [오류]/[힌트] 모양으로 보여 준다."""

    def __init__(self, *args, **kwargs) -> None:
        kwargs["add_help"] = False
        kwargs["allow_abbrev"] = False
        super().__init__(*args, **kwargs)
        self.add_argument("-help", "--help", "-h", action="help", help="사용 방법 보기")

    def error(self, message: str) -> None:
        show_error(f"명령을 이해하지 못했습니다: {message}", f"{self.prog} -help 로 사용법을 확인하세요.")
        sys.exit(2)


def positive(text: str) -> int:
    if text.isdigit() and int(text) > 0:
        return int(text)
    raise argparse.ArgumentTypeError("1 이상의 정수여야 합니다")


def option(parser: argparse.ArgumentParser, name: str, **kwargs) -> None:
    """-name 과 --name 두 가지로 쓸 수 있는 옵션."""
    parser.add_argument(f"-{name}", f"--{name}", **kwargs)


def build_parser() -> Parser:
    common = argparse.ArgumentParser(add_help=False)
    option(common, "data-dir", default=argparse.SUPPRESS, help="저장 폴더 (기본: ./data)")
    option(common, "verbose", action="store_true", default=argparse.SUPPRESS, help="실행 시간 표시")

    parser = Parser(prog="budget_app", description="콘솔 가계부", parents=[common])
    commands = parser.add_subparsers(dest="command", metavar="명령", parser_class=Parser)

    def command(name: str, help_text: str, parent=commands) -> Parser:
        return parent.add_parser(name, help=help_text, description=help_text, parents=[common])

    command("add", "거래 추가 (대화형)")

    sub = command("list", "최신순 목록")
    option(sub, "limit", type=positive, default=DEFAULT_LIMIT, help=f"보여 줄 건수 (기본 {DEFAULT_LIMIT})")

    sub = command("search", "조건으로 검색")
    option(sub, "from", dest="date_from", help="시작 날짜 YYYY-MM-DD")
    option(sub, "to", dest="date_to", help="끝 날짜 YYYY-MM-DD")
    option(sub, "category", help="카테고리")
    option(sub, "type", help="income 또는 expense")
    option(sub, "q", dest="query", help="메모에 든 글자")
    option(sub, "tag", help="태그")
    option(sub, "limit", type=positive, default=SEARCH_LIMIT, help=f"보여 줄 건수 (기본 {SEARCH_LIMIT})")

    sub = command("summary", "월별 요약")
    option(sub, "month", required=True, help="YYYY-MM")
    option(sub, "top", type=positive, default=3, help="지출이 큰 카테고리 수 (기본 3)")

    sub = command("budget", "월 예산")
    budget = sub.add_subparsers(dest="action", metavar="set|show", parser_class=Parser, required=True)
    sub = command("set", "예산 저장", budget)
    option(sub, "month", required=True, help="YYYY-MM")
    option(sub, "amount", required=True, help="금액")
    sub = command("show", "예산 보기", budget)
    option(sub, "month", required=True, help="YYYY-MM")

    sub = command("category", "카테고리 관리")
    category = sub.add_subparsers(dest="action", metavar="add|list|remove", parser_class=Parser, required=True)
    command("add", "카테고리 추가", category).add_argument("name", nargs="?", help="생략하면 물어봄")
    command("list", "카테고리 목록", category)
    command("remove", "카테고리 삭제", category).add_argument("name", nargs="?", help="생략하면 물어봄")

    sub = command("update", "거래 수정 (옵션으로 바꿀 항목만)")
    option(sub, "id", required=True, help="예: TX-000001")
    for name in ("date", "type", "category", "amount", "memo", "tags"):
        option(sub, name, default=None, help=f"새 {name}")

    sub = command("delete", "거래 삭제")
    option(sub, "id", required=True, help="예: TX-000001")

    sub = command("recurring", "반복 내역 (월급, 월세)")
    recurring = sub.add_subparsers(dest="action", metavar="add|list|remove|apply", parser_class=Parser, required=True)
    sub = command("add", "규칙 추가", recurring)
    for name in ("day", "type", "category", "amount"):
        option(sub, name, required=True, help=name)
    option(sub, "memo", default="", help="메모")
    command("list", "규칙 목록", recurring)
    sub = command("remove", "규칙 삭제", recurring)
    option(sub, "id", required=True, help="예: R-001")
    sub = command("apply", "그 달의 거래 만들기", recurring)
    option(sub, "month", required=True, help="YYYY-MM")

    command("backup", "저장 파일 백업")

    sub = command("import", "CSV 가져오기")
    option(sub, "from", dest="source", required=True, help="CSV 파일")

    sub = command("export", "CSV 내보내기 (-month 또는 -from/-to 필요)")
    option(sub, "out", required=True, help="만들 CSV 파일")
    option(sub, "month", help="YYYY-MM")
    option(sub, "from", dest="date_from", help="시작 날짜 YYYY-MM-DD")
    option(sub, "to", dest="date_to", help="끝 날짜 YYYY-MM-DD")
    return parser


def ask(prompt: str, check: Callable[[str], T]) -> T:
    """올바른 값이 들어올 때까지 다시 묻는다."""
    while True:
        text = input(prompt)
        try:
            return check(text)
        except AppError as error:
            show_error(error.message, error.hint)
            sys.stderr.flush()


def format_row(item: Transaction) -> str:
    tags = "".join(f" #{tag}" for tag in item.tags)
    return f"{item.id} | {item.date} | {item.type:<7} | {item.category} | {item.amount} | {item.memo}{tags}"


def print_rows(items: list[Transaction]) -> None:
    if not items:
        print("데이터 없음")
    else:
        print("\n".join(table(items)))


def do_add(service: BudgetService) -> None:
    date = ask("날짜(YYYY-MM-DD): ", parse_date)
    type_ = ask("타입(income/expense): ", parse_type)
    category = ask("카테고리: ", service.require_category)
    amount = ask("금액(양수): ", parse_amount)
    memo = input("메모(선택): ").strip()
    tags = parse_tags(input("태그(쉼표로 구분, 없으면 엔터): "))
    item = service.add(date, type_, category, amount, memo, tags)
    print(f"[저장 완료] id={item.id}")


def do_summary(service: BudgetService, month: str, top: int) -> None:
    result = service.summary(parse_month(month), top)
    if result.count == 0:
        print(f"{result.month}: 데이터 없음")
        if result.budget is not None:
            print(f"예산: {result.budget}원 (사용률 0.0%)")
        return
    print(f"총 수입: {result.income}원")
    print(f"총 지출: {result.expense}원")
    print(f"잔액: {result.balance}원")
    if result.budget is not None:
        print(f"예산: {result.budget}원 (사용률 {result.expense / result.budget * 100:.1f}%)")
        if result.expense > result.budget:
            print(f"[경고] 예산을 {result.expense - result.budget}원 초과했습니다.")
    print()
    print(f"지출 TOP {top}")
    if not result.top_categories:
        print("지출 없음")
    for rank, (category, amount) in enumerate(result.top_categories, start=1):
        print(f"{rank}) {category} {amount}원")


@handle_errors
@measure_time
def run(args: argparse.Namespace) -> int:
    service = BudgetService(Path(getattr(args, "data_dir", "data")))
    name = args.command

    if name == "add":
        do_add(service)
    elif name == "list":
        print_rows(service.newest(Filter(), args.limit))
    elif name == "search":
        condition = Filter(
            date_from=parse_date(args.date_from) if args.date_from else None,
            date_to=parse_date(args.date_to) if args.date_to else None,
            category=args.category,
            type=parse_type(args.type) if args.type else None,
            query=args.query,
            tag=args.tag,
        )
        items = service.newest(condition, args.limit)
        print_rows(items)
        if len(items) == args.limit:
            print(f"(최대 {args.limit}건 표시. 더 보려면 -limit 을 늘리세요)")
    elif name == "summary":
        do_summary(service, args.month, args.top)
    elif name == "budget":
        month = parse_month(args.month)
        if args.action == "set":
            amount = parse_amount(args.amount)
            service.budgets.set(month, amount)
            print(f"[저장 완료] {month} 예산 {amount}원")
        else:
            amount = service.budgets.get(month)
            print(f"{month}: 설정된 예산 없음" if amount is None else f"{month} 예산 {amount}원")
    elif name == "category":
        if args.action == "list":
            for category in service.categories.names():
                print(f"- {category}")
        elif args.action == "add":
            added = service.add_category(args.name or input("카테고리명: "))
            print(f"[저장 완료] category={added}")
        else:
            target = args.name or input("삭제할 카테고리명: ")
            service.remove_category(target)
            print(f"[삭제 완료] category={target.strip()}")
    elif name == "update":
        fields = ("date", "type", "category", "amount", "memo", "tags")
        changes = {f: getattr(args, f) for f in fields if getattr(args, f) is not None}
        if not changes:
            raise AppError("바꿀 항목이 없습니다.", "예: update -id TX-000001 -amount 20000")
        print("[수정 완료] " + format_row(service.update(args.id, changes)))
    elif name == "delete":
        service.delete(args.id)
        print(f"[삭제 완료] id={args.id}")
    elif name == "recurring":
        if args.action == "add":
            rule = service.add_recurring(args.day, args.type, args.category, args.amount, args.memo)
            print(f"[저장 완료] id={rule['id']}")
        elif args.action == "list":
            rules = service.recurring.rules()
            if not rules:
                print("데이터 없음")
            for r in rules:
                print(f"{r['id']} | 매월 {r['day']}일 | {r['type']} | {r['category']} | {r['amount']} | {r['memo']}")
        elif args.action == "remove":
            service.remove_recurring(args.id)
            print(f"[삭제 완료] id={args.id}")
        else:
            created, skipped = service.apply_recurring(parse_month(args.month))
            print_rows(created) if created else print("새로 만든 거래 없음")
            print(f"[완료] created={len(created)}, skipped={skipped}")
    elif name == "backup":
        target, count = service.backup()
        print(f"[완료] {target.as_posix()} ({count} files)")
    elif name == "import":
        count, skipped = service.import_csv(Path(args.source))
        for reason in skipped:
            print(f"[건너뜀] {reason}")
        print(f"[완료] imported={count}, skipped={len(skipped)}")
    elif name == "export":
        if not (args.month or args.date_from or args.date_to):
            raise AppError("내보낼 기간이 필요합니다.", "-month 2024-01 또는 -from/-to 를 붙이세요.")
        condition = Filter(
            month=parse_month(args.month) if args.month else None,
            date_from=parse_date(args.date_from) if args.date_from else None,
            date_to=parse_date(args.date_to) if args.date_to else None,
        )
        count = service.export_csv(Path(args.out), condition)
        print(f"[완료] {args.out} ({count} records)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    return run(args)
