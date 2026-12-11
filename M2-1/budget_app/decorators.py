"""여러 명령에 공통으로 필요한 일을 데코레이터로 분리한다."""
from __future__ import annotations

import functools
import sys
import time
from typing import Callable

from budget_app.models import AppError


def handle_errors(func: Callable[..., int]) -> Callable[..., int]:
    """오류를 잡아 긴 에러 화면 대신 원인과 힌트를 보여 주고, 0이 아닌 종료 코드를 돌려준다."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> int:
        try:
            return func(*args, **kwargs)
        except AppError as error:
            show_error(error.message, error.hint)
        except OSError as error:
            show_error(f"파일을 다룰 수 없습니다: {error.filename} ({error.strerror})",
                       "경로와 권한을 확인하세요.")
        except (KeyboardInterrupt, EOFError):
            print()
            show_error("입력이 중단됐습니다.", "저장하지 않았습니다. 다시 실행하세요.")
        except Exception as error:      # 예상하지 못한 오류도 긴 에러 화면은 보여 주지 않는다
            show_error(f"예상하지 못한 오류: {type(error).__name__}: {error}",
                       "저장 파일의 내용을 확인하세요.")
        return 1

    return wrapper


def measure_time(func: Callable[..., int]) -> Callable[..., int]:
    """-verbose 를 붙였을 때 실행 시간을 알려 준다."""
    @functools.wraps(func)
    def wrapper(args, *rest, **kwargs) -> int:
        start = time.perf_counter()
        try:
            return func(args, *rest, **kwargs)
        finally:
            if getattr(args, "verbose", False):
                elapsed = (time.perf_counter() - start) * 1000
                print(f"[실행 시간] {args.command} {elapsed:.1f}ms", file=sys.stderr)

    return wrapper


def show_error(message: str, hint: str = "") -> None:
    print(f"[오류] {message}", file=sys.stderr)
    if hint:
        print(f"[힌트] {hint}", file=sys.stderr)
