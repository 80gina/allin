# 만료와 비우기 경계 규칙 확인 기록

## 1. 만료 시간이 지난 키는 (nil)

`fruit`에 5초를 설정하고 6초를 기다린 뒤 조회했습니다. 덮어쓴 `city`의 만료 해제도 같은 실행에서 확인했습니다.

```text
mini-redis> EXPIRE city 60
(integer) 1
mini-redis> SET city busan
OK
mini-redis> TTL city
(integer) -1
(6초 대기)
mini-redis> GET fruit
(nil)
mini-redis> TTL fruit
(integer) -2
mini-redis> EXISTS fruit
(integer) 0
mini-redis> DBSIZE
(integer) 1
mini-redis> KEYS
1. "city"
mini-redis> INFO memory
used_memory:9
maxmemory:20
evicted_keys:1
```

- `city`는 60초를 설정했지만 값을 덮어쓰자 `TTL`이 -1(만료 없음)이 됐습니다.
- 만료된 `fruit`는 모든 명령에서 없는 키로 취급됩니다.
- 만료로 지운 것은 `evicted_keys`에 세지 않아 1 그대로입니다.

## 2. 옛 만료 정보가 새 데이터를 지우지 않는다

`a`는 2초를 설정했다가 60초로 바꿨고, `b`는 2초를 설정한 뒤 지우고 다시 저장했습니다. 3초 뒤에도 둘 다 남아 있습니다.

```text
mini-redis> SET a first
OK
mini-redis> EXPIRE a 2
(integer) 1
mini-redis> EXPIRE a 60
(integer) 1
mini-redis> SET b second
OK
mini-redis> EXPIRE b 2
(integer) 1
mini-redis> DEL b
(integer) 1
mini-redis> SET b again
OK
(3초 대기)
mini-redis> GET a
"first"
mini-redis> TTL a
(integer) 57
mini-redis> GET b
"again"
mini-redis> TTL b
(integer) -1
```

힙에서 꺼낸 시각이 그 키에 **지금 기록된 만료 시각과 같을 때만** 지우기 때문입니다.

## 3. 만료된 키를 정리하는 방식과 이유

> ✏️ 초안입니다. 선택한 이유는 본인 말로 고쳐 쓰세요.

**방식:** 어떤 명령이든 실행하기 전에 힙의 맨 위를 확인하고, 만료 시각이 지난 항목이 없을 때까지 모두 꺼내 지웁니다.

**이유**
- 한 곳에서 처리하므로 명령마다 "이 키가 만료됐나"를 따로 검사할 필요가 없습니다.
- `DBSIZE`, `KEYS`, `INFO memory`에 만료된 키가 섞이지 않습니다.
- 만료된 키의 메모리가 바로 비워져서, 살아 있는 키가 대신 밀려나지 않습니다.
- 최소 힙은 가장 먼저 만료될 것이 맨 위에 있어서, 맨 위가 아직 안 지났으면 나머지는 볼 필요가 없습니다.

**아쉬운 점**
- 많은 키가 한꺼번에 만료되면 그다음 명령 하나가 오래 걸립니다.
- 만료 시간을 자주 바꾸면 힙에 옛 항목이 쌓였다가, 원래 시각이 되어야 치워집니다.
- 명령이 없으면 만료된 키가 메모리에 남아 있습니다. 다만 다음 명령 때 바로 지워져 결과에는 보이지 않습니다.

## 자료구조 모듈 수정 여부

`linked_list.py`, `hash_map.py`, `min_heap.py`는 5-1에서 그대로 가져왔고 수정하지 않았습니다.
