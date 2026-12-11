# 실행 화면

실행 명령: `python main.py` (Windows 11, Python 3.14.7)

## 1. 명령어 6종: SET, GET, EXISTS, DBSIZE, KEYS

```text
mini-redis> SET city Busan
OK
mini-redis> GET city
"Busan"
mini-redis> GET town
(nil)
mini-redis> EXISTS city
(integer) 1
mini-redis> EXISTS town
(integer) 0
mini-redis> DBSIZE
(integer) 1
mini-redis> SET river Nakdong
OK
mini-redis> SET port Gadeok
OK
mini-redis> KEYS
1. "port"
2. "city"
3. "river"
```

## 2. 같은 키 다시 저장 (값만 바뀌고 개수는 그대로)

```text
mini-redis> SET city Seoul
OK
mini-redis> GET city
"Seoul"
mini-redis> DBSIZE
(integer) 3
```

## 3. DEL

```text
mini-redis> DEL city
(integer) 1
mini-redis> DEL city
(integer) 0
mini-redis> GET city
(nil)
mini-redis> DBSIZE
(integer) 2
```

## 4. 공백이 있는 값, 소문자 명령, 모두 삭제

```text
mini-redis> set memo "hello world"
OK
mini-redis> get memo
"hello world"
mini-redis> DEL river
(integer) 1
mini-redis> DEL port
(integer) 1
mini-redis> DEL memo
(integer) 1
mini-redis> KEYS
(empty array)
```

## 5. 오류 2종과 종료

```text
mini-redis> LOOKUP
(error) ERR unknown command 'LOOKUP'
mini-redis> GET
(error) ERR wrong number of arguments for 'GET' command
mini-redis> SET onlykey
(error) ERR wrong number of arguments for 'SET' command
mini-redis> KEYS *
(error) ERR wrong number of arguments for 'KEYS' command
mini-redis> quit
```
