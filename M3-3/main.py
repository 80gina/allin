"""커밋 메시지와 PR 초안을 AI가 써 주는 도우미.

    python main.py commit
    python main.py pr

commit·push·PR 생성은 하지 않는다. 초안을 화면에 보여 주기만 한다.
"""
import argparse
import os
import sys

from gitgen import ai_client, convention, format_rules, git_info, prompts, safety

DEFAULT_MODEL = "gemini-flash-latest"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="git 변경 사항으로 커밋 메시지·PR 초안을 만듭니다.")
    parser.add_argument("command", choices=["commit", "pr"], help="commit: 커밋 메시지, pr: PR 제목과 본문")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"AI 모델 (기본: {DEFAULT_MODEL})")
    parser.add_argument("--temperature", type=float, default=0.3, help="0에 가까울수록 일정한 답 (기본: 0.3)")
    parser.add_argument("--max-tokens", type=int, default=4096, help="답의 최대 길이 (기본: 4096)")
    parser.add_argument("--safe-mode", action=argparse.BooleanOptionalAction, default=True,
                        help="비밀값을 가리고 diff 일부만 보냅니다 (기본: 켜짐, --no-safe-mode 로 끔)")
    parser.add_argument("--reason", default="", help="변경한 이유를 한 줄로 알려 주면 결과가 좋아집니다")
    parser.add_argument("--convention", default="", help="팀 커밋 규칙 JSON 파일 (예: convention.example.json)")
    parser.add_argument("--preview", action="store_true", help="AI를 부르지 않고 보낼 내용만 보여 줍니다")
    args = parser.parse_args(argv)
    if not 0 <= args.temperature <= 2:
        parser.error("--temperature 는 0에서 2 사이여야 합니다.")
    if args.max_tokens < 1:
        parser.error("--max-tokens 는 1 이상이어야 합니다.")
    return args


def run(argv=None):
    args = parse_args(argv)

    try:
        changes = git_info.collect()
    except git_info.GitError as error:
        print(f"[ERROR] {error}")
        return 1
    if not changes.files:
        print("[INFO] 변경 사항이 없습니다. 생성하지 않고 종료합니다.")
        return 0
    print(f"[INFO] Git status 수집 완료: {len(changes.files)}개 파일 변경 감지")
    print(f"[INFO] Git diff 수집 완료: {len(changes.diff.splitlines())}줄")
    if args.command == "pr":
        print(f"[INFO] 현재 브랜치: {changes.branch}")

    team = None
    if args.convention:
        try:
            team = convention.load(args.convention)
        except convention.ConventionError as error:
            print(f"[ERROR] {error}")
            return 1

    api_key = os.environ.get("AI_API_KEY", "").strip()
    if not api_key and not args.preview:
        print("[ERROR] AI_API_KEY 환경변수가 설정되지 않았습니다.")
        print('  PowerShell 예) $env:AI_API_KEY = "YOUR_KEY"')
        print('  bash 예)       export AI_API_KEY="YOUR_KEY"')
        return 1

    diff, files = changes.diff, changes.files
    if args.safe_mode:
        diff, files, report = safety.apply(diff, files)
        print(f"[INFO] 안전 모드: 비밀값 {report.masked}곳 가림, 제외 파일 {report.skipped}개, "
              f"보내는 diff {len(diff.splitlines())}줄{' (일부만)' if report.truncated else ''}")
    else:
        print("[WARN] 안전 모드가 꺼져 있습니다. diff 전체가 그대로 전송됩니다.")

    prompt = prompts.build(args.command, files, diff, changes.branch, args.reason,
                           convention.prompt_text(team) if team else "")
    if args.preview:
        print("[INFO] 미리 보기: AI를 부르지 않았습니다. 아래가 보낼 내용입니다.\n")
        print(prompt)
        return 0
    print("[INFO] AI API 요청 중... (이번 실행의 호출 횟수: 1)")
    try:
        answer = ai_client.generate(
            prompt, api_key=api_key, model=args.model,
            temperature=args.temperature, max_tokens=args.max_tokens,
        )
    except ai_client.AIError as error:
        print(f"[ERROR] AI API 호출 실패: {error}")
        return 1

    if args.command == "commit":
        title, body, notes = format_rules.commit_message(answer, files)
        if team:
            title = convention.apply_prefix(title, team)
        print("[DONE] 커밋 메시지 생성 완료")
        for note in notes:
            print(f"[WARN] {note}")
        print("\n--- Commit Message ---")
        print(title)
        if body:
            print()
            print(body)
    else:
        title, body, notes = format_rules.pull_request(answer)
        if team:
            title = convention.apply_prefix(title, team)
        print("[DONE] PR 초안 생성 완료")
        for note in notes:
            print(f"[WARN] {note}")
        print("\n--- PR Title ---")
        print(title)
        print("\n--- PR Body ---")
        print(body)
    print("----------------------")
    print("[INFO] 초안입니다. 읽어 보고 고친 뒤에 사용하세요.")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(run())
    except KeyboardInterrupt:
        print("\n[INFO] 취소했습니다.")
        sys.exit(130)
