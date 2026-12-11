# 실행 화면

실행 명령: `python main.py` (Windows 11, Python 3.14.7)

## 1. 초기화, 브랜치, 커밋

```text
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit "Initial commit"
[main 0da793] Initial commit
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature 2bbab5] Add login feature
mini-git> switch main
Switched to branch: main
mini-git> commit "Add payment feature"
[main 113d11] Add payment feature
```

## 2. 로그 (부모 커밋이 항상 먼저)

```text
mini-git> log
commit 0da793 (Alice, 2026-12-11 17:19:53) [main]
    Initial commit
commit 2bbab5 (Alice, 2026-12-11 17:19:54) [feature]
    Add login feature
commit 113d11 (Alice, 2026-12-11 17:19:55) [main]
    Add payment feature
```

## 3. 최단 경로와 조상

```text
mini-git> path 0da793 113d11
Path: 0da793 -> 113d11
mini-git> path 2bbab5 113d11
Path: 2bbab5 -> 0da793 -> 113d11
mini-git> ancestors 2bbab5
Ancestors of 2bbab5:
- 0da793: Initial commit
```

## 4. 검색

```text
mini-git> search "login"
Found 1 commit:
- 2bbab5: Add login feature
mini-git> search feature
Found 2 commits:
- 2bbab5: Add login feature
- 113d11: Add payment feature
mini-git> search --author=Alice
Found 3 commits:
- 0da793: Initial commit
- 2bbab5: Add login feature
- 113d11: Add payment feature
```

## 5. 정렬

작성자가 한 명이라 작성자 순에서는 모두 값이 같고, 안정 정렬이라 원래 순서가 유지됩니다.

```text
mini-git> LOG --sort-by=date
commit 0da793 (Alice, 2026-12-11 17:19:53) [main]
    Initial commit
commit 2bbab5 (Alice, 2026-12-11 17:19:54) [feature]
    Add login feature
commit 113d11 (Alice, 2026-12-11 17:19:55) [main]
    Add payment feature
mini-git> log --sort-by=author
commit 0da793 (Alice, 2026-12-11 17:19:53) [main]
    Initial commit
commit 2bbab5 (Alice, 2026-12-11 17:19:54) [feature]
    Add login feature
commit 113d11 (Alice, 2026-12-11 17:19:55) [main]
    Add payment feature
```

## 6. 경로가 없는 경우

커밋이 하나도 없을 때 브랜치를 만들면, 두 브랜치의 첫 커밋은 서로 이어지지 않습니다.

```text
mini-git> init Bob
Initialized repository.
Current branch: main
Current user: Bob
mini-git> branch empty
Created branch: empty
mini-git> commit "first root"
[main 727bfd] first root
mini-git> switch empty
Switched to branch: empty
mini-git> commit "second root"
[empty cff48b] second root
mini-git> path 727bfd cff48b
No path
mini-git> ancestors 727bfd
No ancestors
```

## 7. 잘못된 입력

```text
mini-git> switch nope
Unknown branch: nope
mini-git> path abc123 def456
Unknown commit: abc123
mini-git> commit
Invalid args
mini-git> log --sort-by=size
Invalid args
mini-git> hello
Unknown command: hello
mini-git> commit "no end
Invalid args
mini-git> exit
```
