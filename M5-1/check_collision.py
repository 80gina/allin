"""버킷을 넓히기 전에 같은 칸에 들어가는 키 두 개를 확인한다."""
from hash_map import HashMap


def status(store):
    return f"버킷 {store.capacity()} · 저장 {store.size()}개 · 로드 팩터 {store.load_factor():.3f}"


store = HashMap()
store.put("room1", "R-01")
store.put("room9", "R-09")
print(status(store))
for key in ("room1", "room9"):
    print(f"{key}: 해시값 {store.hash_code(key)} → 버킷 {store.bucket_index(key)}")
for key in ("room1", "room9"):
    print(f'GET {key} → "{store.get(key)}"')
print("room1 삭제 →", store.delete("room1"))
print("GET room1 →", store.get("room1"))
print(f'GET room9 → "{store.get("room9")}"')
