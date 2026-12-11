"""직접 만든 해시맵. 같은 칸(버킷)에 몰린 키는 연결 리스트로 이어 둔다(체이닝)."""
from linked_list import LinkedList

INITIAL_CAPACITY = 8
MAX_LOAD_FACTOR = 0.75


class Entry:
    """버킷에 저장하는 키와 값 한 쌍."""

    def __init__(self, key, value):
        self.key = key
        self.value = value


class HashMap:
    def __init__(self):
        self.buckets = [None] * INITIAL_CAPACITY
        self.count = 0

    def hash_code(self, key):
        """글자를 앞에서부터 읽으며 (지금까지 값 x 31 + 글자 번호)를 반복한다.

        31을 곱하기 때문에 같은 글자라도 순서가 다르면 다른 값이 되기 쉽다.
        & 0xFFFFFFFF 는 값을 32비트 안으로 잘라 숫자가 끝없이 커지지 않게 한다.
        """
        code = 0
        for char in key:
            code = (code * 31 + ord(char)) & 0xFFFFFFFF
        return code

    def bucket_index(self, key):
        """해시값을 버킷 수로 나눈 나머지가 저장할 칸 번호다."""
        return self.hash_code(key) % len(self.buckets)

    def capacity(self):
        return len(self.buckets)

    def load_factor(self):
        return self.count / len(self.buckets)

    def put(self, key, value):
        """저장한다. 이미 있는 키면 값만 바꾼다."""
        node = self._find_node(key)
        if node is not None:
            node.value.value = value
            return
        self._append(self.buckets, self.bucket_index(key), Entry(key, value))
        self.count += 1
        if self.load_factor() > MAX_LOAD_FACTOR:  # 저장한 뒤에 확장할지 판단한다
            self._resize()

    def get(self, key):
        """값을 돌려준다. 없으면 None."""
        node = self._find_node(key)
        return None if node is None else node.value.value

    def exists(self, key):
        return self._find_node(key) is not None

    def delete(self, key):
        """지웠으면 True, 없는 키면 False."""
        node = self._find_node(key)
        if node is None:
            return False
        self.buckets[self.bucket_index(key)].remove(node)
        self.count -= 1
        return True

    def size(self):
        return self.count

    def keys(self):
        """모든 버킷을 돌며 키를 모은다."""
        result = []
        for i in range(len(self.buckets)):
            chain = self.buckets[i]
            node = None if chain is None else chain.head
            while node is not None:
                result.append(node.value.key)
                node = node.next
        return result

    def _find_node(self, key):
        """해당 버킷의 연결 리스트를 앞에서부터 따라가며 키를 찾는다."""
        chain = self.buckets[self.bucket_index(key)]
        node = None if chain is None else chain.head
        while node is not None:
            if node.value.key == key:
                return node
            node = node.next
        return None

    def _append(self, buckets, index, entry):
        if buckets[index] is None:
            buckets[index] = LinkedList()
        buckets[index].push_back(entry)

    def _resize(self):
        """버킷을 2배로 늘리고 모든 항목의 칸 번호를 다시 계산해 옮긴다.

        칸 번호는 버킷 수로 나눈 나머지라서, 버킷 수가 바뀌면 다시 계산해야 찾을 수 있다.
        옛 버킷은 모두 옮긴 뒤에 버리므로 값을 잃지 않는다.
        """
        new_buckets = [None] * (len(self.buckets) * 2)
        for i in range(len(self.buckets)):
            chain = self.buckets[i]
            node = None if chain is None else chain.head
            while node is not None:
                entry = node.value
                self._append(new_buckets, self.hash_code(entry.key) % len(new_buckets), entry)
                node = node.next
        self.buckets = new_buckets
