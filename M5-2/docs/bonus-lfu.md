# 보너스: 사용 빈도 기준(LFU) 비우기

비우는 흐름(`Store.evict`)은 그대로 두고, 대상을 고르는 `Store.victim`만 정책에 따라 다르게 했습니다.

```
CONFIG SET maxmemory-policy lru   # 기본값
CONFIG SET maxmemory-policy lfu
```

## 같은 키 묶음으로 비교

키 하나의 크기는 2바이트, 상한은 6바이트입니다. `a`를 두 번, `b`와 `c`를 한 번씩 읽은 뒤 `d`를 저장합니다. 가장 오래 쓰지 않은 것은 `a`이고, 가장 적게 쓴 것은 `b`와 `c`입니다.

### LRU

```text
mini-redis> CONFIG SET maxmemory-policy lru
OK
mini-redis> CONFIG SET maxmemory 6
OK
mini-redis> SET a 1
OK
mini-redis> SET b 2
OK
mini-redis> SET c 3
OK
mini-redis> GET a
"1"
mini-redis> GET a
"1"
mini-redis> GET b
"2"
mini-redis> GET c
"3"
mini-redis> SET d 4
OK
mini-redis> KEYS
1. "b"
2. "c"
3. "d"
mini-redis> INFO memory
used_memory:6
maxmemory:6
evicted_keys:1
```

### LFU

```text
mini-redis> CONFIG SET maxmemory-policy lfu
OK
mini-redis> CONFIG SET maxmemory 6
OK
mini-redis> SET a 1
OK
mini-redis> SET b 2
OK
mini-redis> SET c 3
OK
mini-redis> GET a
"1"
mini-redis> GET a
"1"
mini-redis> GET b
"2"
mini-redis> GET c
"3"
mini-redis> SET d 4
OK
mini-redis> KEYS
1. "a"
2. "c"
3. "d"
mini-redis> INFO memory
used_memory:6
maxmemory:6
evicted_keys:1
```

## 무엇이 다른가

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요.

| 항목 | LRU | LFU |
| --- | --- | --- |
| 지운 키 | `a` (읽은 지 가장 오래됨) | `b` (횟수가 적고, 같은 횟수 중 더 오래됨) |
| 어울리는 상황 | 방금 쓴 것을 곧 다시 쓰는 경우 | 자주 쓰는 인기 키가 정해져 있는 경우 |
| 고르는 시간 | O(1) | 이 구현은 O(n) |
| 한계 | 한 번 훑기만 해도 인기 키가 밀려남 | 예전에 인기였던 키가 횟수 때문에 계속 남음 |

LFU에서는 방금 저장한 키를 대상에서 뺐습니다. 빼지 않으면 새 키는 횟수가 1이라 저장하자마자 지워질 수 있습니다.
