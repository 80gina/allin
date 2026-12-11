# 실행 화면

실행 명령: `python main.py` (Windows 11, Python 3.14.7)

## 1. 상한을 넘으면 가장 오래 쓰지 않은 키를 비운다

`city`를 저장하는 순간 사용량이 27이 되어 상한 20을 넘으므로, 가장 오래된 `color`가 비워지고 `fruit`, `city`는 남습니다. 상한보다 큰 쌍은 거절합니다.

```text
mini-redis> CONFIG SET maxmemory 20
OK
mini-redis> SET color red
OK
mini-redis> SET fruit apple
OK
mini-redis> SET city seoul
OK
mini-redis> GET color
(nil)
mini-redis> GET fruit
"apple"
mini-redis> GET city
"seoul"
mini-redis> SET note this-value-is-longer-than-the-cap
(error) OOM command not allowed when used_memory > 'maxmemory'
```

## 2. 사용량, 상한, 제거 수

```text
mini-redis> INFO memory
used_memory:19
maxmemory:20
evicted_keys:1
```

## 3. TTL의 세 가지 반환

남은 초, 만료 없음(-1), 없는 키(-2)입니다.

```text
mini-redis> EXPIRE fruit 5
(integer) 1
mini-redis> TTL fruit
(integer) 5
mini-redis> TTL city
(integer) -1
mini-redis> TTL none
(integer) -2
```

## 4. 조회한 키는 남고, 조회하지 않은 키가 비워진다

1번과 같은 상한에서 `color`를 한 번 조회했더니 이번에는 `fruit`가 비워집니다. (새로 실행)

```text
mini-redis> CONFIG SET maxmemory 20
OK
mini-redis> SET color red
OK
mini-redis> SET fruit apple
OK
mini-redis> GET color
"red"
mini-redis> SET city seoul
OK
mini-redis> KEYS
1. "color"
2. "city"
mini-redis> GET fruit
(nil)
mini-redis> quit
```

## 5. 거절된 갱신, 즉시 만료, 잘못된 값, 상한 낮추기

(새로 실행)

```text
mini-redis> SET k hello
OK
mini-redis> CONFIG SET maxmemory 8
OK
mini-redis> SET k this-is-too-long
(error) OOM command not allowed when used_memory > 'maxmemory'
mini-redis> GET k
"hello"
mini-redis> EXPIRE k 0
(integer) 1
mini-redis> GET k
(nil)
mini-redis> CONFIG SET maxmemory -1
(error) ERR value is not an integer or out of range
mini-redis> CONFIG SET maxmemory abc
(error) ERR value is not an integer or out of range
mini-redis> SET a 11
OK
mini-redis> SET b 22
OK
mini-redis> SET c 33
OK
mini-redis> CONFIG SET maxmemory 4
OK
mini-redis> KEYS
1. "c"
mini-redis> INFO memory
used_memory:3
maxmemory:4
evicted_keys:2
mini-redis> quit
```
