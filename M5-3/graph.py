"""커밋 그래프와 탐색 알고리즘.

커밋은 점, '자식 → 부모' 연결은 화살표다. 새 커밋은 이미 있는 커밋만 부모로 삼으므로
화살표를 따라가면 항상 과거로만 가고 제자리로 돌아올 수 없다. 그래서 DAG(방향성 비순환 그래프)다.

여기의 함수들은 commits(해시 → Commit)를 받는다.
"""
from collections import deque


class Commit:
    """커밋 하나. parents 는 부모 커밋의 해시 목록이다(첫 커밋은 빈 목록)."""

    def __init__(self, commit_hash, message, author, timestamp, parents, branch):
        self.hash = commit_hash
        self.message = message
        self.author = author
        self.timestamp = timestamp
        self.parents = parents
        self.branch = branch      # 이 커밋을 만들 때의 브랜치


def build_children(commits):
    """부모 → 자식 목록. 부모에서 아래로 내려갈 때 쓴다."""
    children = {commit_hash: [] for commit_hash in commits}
    for commit in commits.values():
        for parent in commit.parents:
            children[parent].append(commit.hash)
    return children


def topological_order(commits):
    """부모가 항상 자식보다 먼저 나오는 순서 (Kahn 알고리즘, O(커밋 수 + 연결 수)).

    아직 출력하지 않은 부모의 수를 세어 두고, 그 수가 0인 커밋부터 내보낸다.
    """
    waiting = {commit.hash: len(commit.parents) for commit in commits.values()}
    children = build_children(commits)
    ready = deque(commit_hash for commit_hash, count in waiting.items() if count == 0)
    order = []
    while ready:
        current = ready.popleft()
        order.append(commits[current])
        for child in children[current]:
            waiting[child] -= 1
            if waiting[child] == 0:
                ready.append(child)
    return order


def shortest_path(commits, start, goal):
    """연결을 방향 없이 볼 때 start 에서 goal 까지 가장 짧은 경로. 없으면 None.

    같은 길이의 경로가 여러 개면 'h1->h2->...' 글자가 사전순으로 가장 앞서는 것을 고른다.
    1) goal 에서 너비 우선 탐색(BFS)을 해서 각 커밋이 goal 까지 몇 걸음인지 적는다.
    2) start 에서 출발해, 한 걸음 더 가까운 이웃 중 해시가 가장 작은 것을 고르며 간다.
       해시의 길이가 모두 같으므로 앞에서부터 가장 작은 것을 고르면 전체 글자도 가장 작다.
    """
    children = build_children(commits)

    def neighbors(commit_hash):
        return commits[commit_hash].parents + children[commit_hash]

    distance = {goal: 0}
    queue = deque([goal])
    while queue:
        current = queue.popleft()
        for next_hash in neighbors(current):
            if next_hash not in distance:
                distance[next_hash] = distance[current] + 1
                queue.append(next_hash)

    if start not in distance:
        return None
    path = [start]
    while path[-1] != goal:
        here = path[-1]
        best = None
        for next_hash in neighbors(here):
            if distance.get(next_hash) == distance[here] - 1 and (best is None or next_hash < best):
                best = next_hash
        path.append(best)
    return path


def ancestors(commits, start):
    """부모를 따라 거슬러 올라가며 만나는 모든 커밋. 가까운 조상부터 (BFS)."""
    seen = {start}
    queue = deque([start])
    found = []
    while queue:
        current = queue.popleft()
        for parent in commits[current].parents:
            if parent not in seen:      # 두 길로 만나는 조상도 한 번만 센다
                seen.add(parent)
                found.append(commits[parent])
                queue.append(parent)
    return found
