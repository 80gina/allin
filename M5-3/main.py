"""Mini Git. 실행: python main.py"""
import shlex

import graph
from diff import diff_lines
from repository import BranchExists, Repository, UnknownBranch
from sorting import merge_sort

PROMPT = "mini-git> "
INVALID = "Invalid args"


def split_line(line):
    """공백으로 나눈다. 큰따옴표로 감싼 부분은 한 단어다. 따옴표가 안 닫히면 ValueError."""
    lexer = shlex.shlex(line, posix=True)
    lexer.whitespace_split = True
    lexer.quotes = '"'
    lexer.escape = ""
    lexer.commenters = ""
    return list(lexer)


def format_log(commits):
    if not commits:
        return "No commits yet"
    lines = []
    for c in commits:
        lines.append(f"commit {c.hash} ({c.author}, {c.timestamp:%Y-%m-%d %H:%M:%S}) [{c.branch}]")
        lines.append(f"    {c.message}")
    return "\n".join(lines)


def format_found(commits):
    if not commits:
        return "No commits found"
    lines = [f"Found {len(commits)} commit{'' if len(commits) == 1 else 's'}:"]
    lines += [f"- {c.hash}: {c.message}" for c in commits]
    return "\n".join(lines)


class MiniGit:
    """명령 한 줄을 받아 실행하고 출력할 글자를 돌려준다."""

    def __init__(self):
        self.repo = None

    def run(self, words):
        name = words[0].upper()      # 명령어는 대소문자를 구분하지 않는다
        args = words[1:]

        if name == "INIT":
            if len(args) != 1 or not args[0].strip():
                return INVALID
            self.repo = Repository(args[0])
            return f"Initialized repository.\nCurrent branch: main\nCurrent user: {args[0]}"

        if name == "DIFF":
            return self.diff(args)

        if name not in ("BRANCH", "SWITCH", "COMMIT", "LOG", "PATH", "ANCESTORS", "SEARCH", "MERGE"):
            return f"Unknown command: {words[0]}"
        if self.repo is None:
            return "Not initialized. Run: INIT <user_name>"
        repo = self.repo

        if name == "BRANCH":
            if len(args) != 1 or not args[0].strip():
                return INVALID
            try:
                repo.create_branch(args[0])
            except BranchExists:
                return f"Branch already exists: {args[0]}"
            return f"Created branch: {args[0]}"

        if name == "SWITCH":
            if len(args) != 1:
                return INVALID
            try:
                repo.switch(args[0])
            except UnknownBranch:
                return f"Unknown branch: {args[0]}"
            return f"Switched to branch: {args[0]}"

        if name == "COMMIT":
            if len(args) != 1 or not args[0].strip():
                return INVALID
            c = repo.commit(args[0])
            return f"[{c.branch} {c.hash}] {c.message}"

        if name == "MERGE":
            if len(args) != 1:
                return INVALID
            try:
                c = repo.merge(args[0])
            except UnknownBranch:
                return f"Unknown branch: {args[0]}"
            return "Already up to date" if c is None else f"[{c.branch} {c.hash}] {c.message}"

        if name == "LOG":
            return self.log(args)

        if name == "PATH":
            if len(args) != 2:
                return INVALID
            for commit_hash in args:
                if commit_hash not in repo.commits:
                    return f"Unknown commit: {commit_hash}"
            path = graph.shortest_path(repo.commits, args[0], args[1])
            return "No path" if path is None else "Path: " + " -> ".join(path)

        if name == "ANCESTORS":
            if len(args) != 1:
                return INVALID
            if args[0] not in repo.commits:
                return f"Unknown commit: {args[0]}"
            found = graph.ancestors(repo.commits, args[0])
            if not found:
                return "No ancestors"
            lines = [f"Ancestors of {args[0]}:"] + [f"- {c.hash}: {c.message}" for c in found]
            return "\n".join(lines)

        return self.search(args)

    def diff(self, args):
        """DIFF <파일1> <파일2>. 저장소를 만들기 전에도 쓸 수 있다."""
        if len(args) != 2:
            return INVALID
        texts = []
        for path in args:
            try:
                with open(path, encoding="utf-8") as file:
                    texts.append(file.read().splitlines())
            except (OSError, UnicodeDecodeError):
                return f"Cannot read file: {path}"
        return "\n".join(diff_lines(texts[0], texts[1]))

    def log(self, args):
        """LOG 는 부모 먼저, --sort-by 옵션은 날짜나 작성자 순."""
        commits = graph.topological_order(self.repo.commits)
        if not args:
            return format_log(commits)
        option = args[0].lower()
        if len(args) == 1 and option == "--sort-by=date":
            return format_log(merge_sort(commits, key=lambda c: c.timestamp))
        if len(args) == 1 and option == "--sort-by=author":
            return format_log(merge_sort(commits, key=lambda c: c.author))
        return INVALID

    def search(self, args):
        """SEARCH <keyword> 또는 SEARCH --author=<name>. 역색인에서 찾는다."""
        if len(args) != 1 or not args[0].strip():
            return INVALID
        text = args[0]
        if text.lower().startswith("--author="):
            author = text[len("--author="):]
            if not author:
                return INVALID
            hashes = self.repo.index.find_author(author)
        elif text.startswith("--"):
            return INVALID
        else:
            hashes = self.repo.index.find_keyword(text)
        return format_found([self.repo.commits[h] for h in hashes])


def main():
    app = MiniGit()
    while True:
        try:
            line = input(PROMPT)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        try:
            words = split_line(line)
        except ValueError:          # 따옴표가 닫히지 않음
            print(INVALID)
            continue
        if not words:
            continue
        if len(words) == 1 and words[0].lower() in ("exit", "quit"):
            break
        print(app.run(words))


if __name__ == "__main__":
    main()
