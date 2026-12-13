"""로드 팩터가 0.75를 넘으면 버킷이 2배가 되고, 모든 키가 그대로 조회되는지 확인한다."""
from hash_map import HashMap


def status(store):
    return f"버킷 {store.capacity()} · 저장 {store.size()}개 · 로드 팩터 {store.load_factor():.3f}"


store = HashMap()
names = ["room1", "room9", "seat1", "seat2", "seat3", "seat4", "seat5"]
for name in names[:6]:
    store.put(name, name.upper())
print(status(store))
print("넓히기 전 버킷 번호:", ", ".join(f"{n}={store.bucket_index(n)}" for n in names[:6]))
store.put(names[6], names[6].upper())
print("일곱째를 넣음 (7/8 = 0.875 로 0.75 초과)")
print(status(store))
print("넓힌 뒤 버킷 번호:", ", ".join(f"{n}={store.bucket_index(n)}" for n in names))
found = 0
for name in names:
    value = store.get(name)
    print(f'GET {name} → "{value}"')
    if value == name.upper():
        found += 1
print(f"조회 확인 {found} / {len(names)}")
