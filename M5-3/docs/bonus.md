# 보너스 과제: DIFF, MERGE, 정렬 성능 비교

## 1. DIFF, 2. MERGE

`DIFF <파일1> <파일2>`는 줄 단위로 비교해 공통(공백), 삭제(`-`), 추가(`+`)로 보여 줍니다. `MERGE <브랜치>`는 지금 HEAD와 대상 브랜치의 HEAD를 부모로 하는 커밋을 만듭니다. 합칠 것이 없으면 `Already up to date`입니다.

```text
$ python main.py
mini-git> diff bonus_old.txt bonus_new.txt
  예약 접수
  좌석 배정
+ 쿠폰 적용
  결제
- 안내 문자
mini-git> diff bonus_old.txt none.txt
Cannot read file: none.txt
mini-git> init Alice
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit base
[main 41a88b] base
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login"
[feature 655ddb] Add login
mini-git> switch main
Switched to branch: main
mini-git> commit "Add payment"
[main 46839e] Add payment
mini-git> merge feature
[main 33b358] Merge branch 'feature' into main
mini-git> merge feature
Already up to date
mini-git> merge nope
Unknown branch: nope
mini-git> log
commit 41a88b (Alice, 2026-12-12 22:08:38) [main]
    base
commit 655ddb (Alice, 2026-12-12 22:08:38) [feature]
    Add login
commit 46839e (Alice, 2026-12-12 22:08:38) [main]
    Add payment
commit 33b358 (Alice, 2026-12-12 22:08:38) [main]
    Merge branch 'feature' into main
```

병합 커밋의 조상에는 두 브랜치의 커밋이 모두 들어갑니다.

```text
[main 985bf0] Merge branch 'f' into main
Ancestors of 985bf0:
- 5d17d3: y
- d31388: x
- bd9469: base
```

## 3. 정렬 알고리즘 성능 비교

```text
$ python benchmark.py
입력              개수      병합(ms)       퀵(ms)      삽입(ms)
무작위            100        0.24        0.17        0.88
정렬됨            100        0.14        0.13        0.02
무작위           1000        5.00        4.51       62.36
정렬됨           1000        3.87        3.18        0.18
무작위           5000       30.20       28.40     1765.73
정렬됨           5000       16.05       17.98        1.31
```

| 알고리즘 | 평균 | 최악 | 안정 | 특징 |
| --- | --- | --- | --- | --- |
| 병합 | O(n log n) | O(n log n) | 예 | 입력 모양과 상관없이 고름. 추가 메모리 O(n) |
| 퀵(가운데 기준) | O(n log n) | O(n²) | 이 구현은 예 | 무작위에서 빠른 편 |
| 삽입 | O(n²) | O(n²) | 예 | 정렬된 입력에서는 O(n)이라 가장 빠름 |

> ✏️ 초안입니다. 위 측정값을 보고 본인 말로 고쳐 쓰세요. 시간은 실행할 때마다 조금씩 다릅니다.
