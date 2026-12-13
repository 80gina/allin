# 미니 Redis

키와 값을 메모리에 저장하는 명령행 프로그램입니다.
이중 연결 리스트, 해시맵, 최소 힙을 `dict`, `set`, `collections`, `hash()` 없이 직접 만들었습니다.

## 실행 방법

Python 3.10 이상이 필요합니다. 설치할 패키지는 없습니다.

```powershell
python main.py
```

`mini-redis>`가 나오면 명령을 입력합니다. `exit` 또는 `quit`으로 끝냅니다.

## 명령어

| 명령 | 하는 일 | 결과 |
| --- | --- | --- |
| `SET key value` | 저장 | `OK` |
| `GET key` | 조회 | `"value"` 또는 `(nil)` |
| `DEL key` | 삭제 | `(integer) 1` 또는 `(integer) 0` |
| `EXISTS key` | 있는지 확인 | `(integer) 1` 또는 `(integer) 0` |
| `DBSIZE` | 키 개수 | `(integer) N` |
| `KEYS` | 모든 키 | `1. "key"` … 또는 `(empty array)` |

명령어는 대소문자를 가리지 않습니다. 공백이 있는 값은 큰따옴표로 감쌉니다.

## 파일

| 파일 | 내용 |
| --- | --- |
| `linked_list.py` | 이중 연결 리스트 `LinkedList` |
| `hash_map.py` | 체이닝 해시맵 `HashMap`, 로드 팩터 0.75 초과 시 2배 확장 |
| `min_heap.py` | 최소 힙 `MinHeap` |
| `main.py` | 명령 입력과 처리 |
| [docs/run.md](docs/run.md) | 실행 화면 |
| [docs/verification.md](docs/verification.md) | 자료구조 동작 확인 기록 |

최소 힙은 이 단계의 명령에서는 쓰지 않고, 다음 미션(만료 시간 처리)에서 씁니다.

## 보너스 과제

동적 배열, 덱, 이진 트리, 이진 탐색 트리: [docs/bonus.md](docs/bonus.md) (`python bonus_demo.py`)

## 발표 자료

- 발표자료: [docs/발표자료.md](docs/발표자료.md)
- 시연 시나리오: [docs/시연시나리오.md](docs/시연시나리오.md)
