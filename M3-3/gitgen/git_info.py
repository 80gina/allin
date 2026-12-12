"""git status 와 git diff 결과만 읽는다. 저장소를 바꾸는 명령은 쓰지 않는다."""
import subprocess
from dataclasses import dataclass


class GitError(Exception):
    pass


@dataclass
class Changes:
    branch: str
    files: list
    diff: str


def _git(*args):
    try:
        done = subprocess.run(
            ["git", "-c", "core.quotepath=false", *args],
            capture_output=True, encoding="utf-8", errors="replace",
        )
    except FileNotFoundError:
        raise GitError("git 명령을 찾을 수 없습니다. Git을 설치해 주세요.") from None
    if done.returncode != 0:
        if "not a git repository" in done.stderr:
            raise GitError("Git 저장소가 아닙니다. 프로젝트 루트 폴더에서 실행하세요.")
        raise GitError(done.stderr.strip() or f"git {args[0]} 실패")
    return done.stdout


def parse_status(text):
    """`git status --porcelain --branch` 결과에서 브랜치와 파일 목록을 꺼낸다."""
    branch, files = "(알 수 없음)", []
    for line in text.splitlines():
        if line.startswith("## "):
            branch = line[3:].removeprefix("No commits yet on ").split("...")[0].strip()
        elif line.strip():
            path = line[3:]
            files.append((line[:2].strip(), path.split(" -> ")[-1].strip('"')))
    return branch, files


def collect():
    branch, files = parse_status(_git("status", "--porcelain", "--branch", "--untracked-files=all"))
    # 스테이징한 것과 아직 안 한 것을 모두 본다
    diff = _git("diff", "--cached", "--no-color", "--no-ext-diff") + _git("diff", "--no-color", "--no-ext-diff")
    return Changes(branch, files, diff)
