# 상한 유지 확인 기록

상한 20바이트에 키 6개를 차례로 저장하면서, 사용량이 상한 이하인지와 제거 수가 실제와 같은지 확인했습니다.
사용량은 키와 값을 UTF-8로 바꾼 바이트 수의 합입니다.

```text
$ python check_limit.py
상한 20
SET color red (8바이트) → 사용량 8, 남은 키 ['color'], 이번에 비운 키 []
SET fruit apple (10바이트) → 사용량 18, 남은 키 ['color', 'fruit'], 이번에 비운 키 []
SET city seoul (9바이트) → 사용량 19, 남은 키 ['city', 'fruit'], 이번에 비운 키 ['color']
SET pet cat (6바이트) → 사용량 15, 남은 키 ['city', 'pet'], 이번에 비운 키 ['fruit']
SET drink tea (8바이트) → 사용량 14, 남은 키 ['drink', 'pet'], 이번에 비운 키 ['city']
SET sea blue (7바이트) → 사용량 15, 남은 키 ['drink', 'sea'], 이번에 비운 키 ['pet']
저장 시도 6건
실제로 사라진 키 4건: ['color', 'fruit', 'city', 'pet']
evicted_keys 4
남은 키를 직접 더한 값 15, used_memory 15 (상한 20 이하)
제거 수 일치
```

## 결과 분석

> ✏️ 초안입니다. 본인 말로 고쳐 쓰세요.

- 여섯 번 모두 저장한 뒤의 사용량이 20 이하였습니다.
- 실제로 사라진 키 4개와 `evicted_keys` 4가 같습니다.
- 남은 키의 크기를 따로 더한 값(15)이 `used_memory`와 같아서, 지울 때 사용량도 정확히 빠진 것을 알 수 있습니다.
- 사라진 순서는 저장한 순서(color → fruit → city → pet)와 같습니다. 중간에 조회하지 않았기 때문에 먼저 넣은 것이 가장 오래 쓰지 않은 것이었습니다.
