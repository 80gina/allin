# 미니 Redis: 메모리 상한과 만료 시간

5-1의 저장소에 두 가지 삭제 규칙을 더했습니다.

- **LRU:** 메모리 상한을 넘으면 가장 오래 쓰지 않은 키부터 지웁니다.
- **TTL:** 키마다 유효 시간을 정하고, 지나면 지웁니다.

## 실행 방법

Python 3.10 이상이 필요합니다. 설치할 패키지는 없습니다.

```powershell
python main.py
```

`exit` 또는 `quit`으로 끝냅니다.

## 추가된 명령

| 명령 | 하는 일 | 결과 |
| --- | --- | --- |
| `CONFIG SET maxmemory 바이트` | 메모리 상한 (0은 무제한) | `OK` |
| `INFO memory` | 사용량, 상한, 비운 키 수 | 세 줄 |
| `EXPIRE key 초` | 만료 시간 설정 (0 이하는 즉시 삭제) | `(integer) 1` 또는 `0` |
| `TTL key` | 남은 시간 | 초, `-1`(만료 없음), `-2`(없는 키) |

5-1의 `SET`, `GET`, `DEL`, `EXISTS`, `DBSIZE`, `KEYS`도 그대로 씁니다.

## 동작 방식

| 자료구조 | 맡은 일 |
| --- | --- |
| `HashMap` | 키로 값을 바로 찾기 |
| `LinkedList` | 최근에 쓴 순서 기억. 쓴 키는 맨 앞으로, 지울 때는 맨 뒤부터 |
| `MinHeap` | 가장 먼저 만료될 키를 맨 위에 두기 |

해시맵의 값에 그 키의 목록 위치(노드)를 함께 저장해서, 목록을 뒤지지 않고 한 번에 옮깁니다.

사용 순서를 갱신하는 명령은 `SET`과 성공한 `GET`뿐입니다.

## 파일

| 파일 | 내용 |
| --- | --- |
| `main.py` | 명령 입력과 처리 |
| `store.py` | LRU와 TTL 규칙 |
| `linked_list.py`, `hash_map.py`, `min_heap.py` | 5-1에서 그대로 가져온 자료구조 |
| [docs/run.md](docs/run.md) | 실행 화면 |
| [docs/verification-limit.md](docs/verification-limit.md) | 상한 유지 확인 |
| [docs/verification-expire.md](docs/verification-expire.md) | 만료 규칙 확인 |

## 보너스 과제

LFU 비우기 정책 (`CONFIG SET maxmemory-policy lfu`): [docs/bonus-lfu.md](docs/bonus-lfu.md)
