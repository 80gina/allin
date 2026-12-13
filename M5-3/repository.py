"""저장소: 커밋, 브랜치, HEAD(지금 서 있는 브랜치)를 관리한다. 모두 메모리에만 있다."""
import hashlib
from datetime import datetime

from graph import Commit, ancestors
from search_index import SearchIndex


class UnknownBranch(Exception):
    pass


class BranchExists(Exception):
    pass


class Repository:
    def __init__(self, user, clock=datetime.now):
        self.user = user
        self.clock = clock
        self.commits = {}               # 해시 → Commit. 해시로 바로 찾는다
        self.branches = {"main": None}  # 브랜치 이름 → 맨 끝 커밋의 해시 (아직 없으면 None)
        self.head = "main"              # 지금 브랜치
        self.index = SearchIndex()
        self.counter = 0

    def create_branch(self, name):
        """지금 커밋을 가리키는 새 브랜치를 만든다. 브랜치는 커밋을 가리키는 이름표일 뿐이다."""
        if name in self.branches:
            raise BranchExists(name)
        self.branches[name] = self.branches[self.head]

    def switch(self, name):
        if name not in self.branches:
            raise UnknownBranch(name)
        self.head = name

    def commit(self, message):
        """지금 커밋을 부모로 하는 새 커밋을 만들고, 브랜치 이름표를 그리로 옮긴다."""
        parent = self.branches[self.head]
        timestamp = self.clock()
        new = Commit(self._new_hash(message, timestamp), message, self.user, timestamp,
                     [] if parent is None else [parent], self.head)
        self.commits[new.hash] = new
        self.branches[self.head] = new.hash
        self.index.add(new)
        return new

    def merge(self, name):
        """다른 브랜치를 지금 브랜치에 합친다. 부모가 둘인 커밋을 만든다. 합칠 것이 없으면 None."""
        if name not in self.branches:
            raise UnknownBranch(name)
        mine = self.branches[self.head]
        theirs = self.branches[name]
        if theirs is None or theirs == mine:
            return None
        if mine is not None and theirs in [c.hash for c in ancestors(self.commits, mine)]:
            return None
        message = f"Merge branch '{name}' into {self.head}"
        timestamp = self.clock()
        parents = [theirs] if mine is None else [mine, theirs]
        new = Commit(self._new_hash(message, timestamp), message, self.user, timestamp, parents, self.head)
        self.commits[new.hash] = new
        self.branches[self.head] = new.hash
        self.index.add(new)
        return new

    def _new_hash(self, message, timestamp):
        """6자리 해시. 이미 있는 값이 나오면 번호를 올려 다시 만들어 중복을 막는다."""
        while True:
            self.counter += 1
            source = f"{self.counter}|{self.user}|{timestamp.isoformat()}|{message}"
            candidate = hashlib.sha1(source.encode("utf-8")).hexdigest()[:6]
            if candidate not in self.commits:
                return candidate
