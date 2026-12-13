"""직접 만든 동적 배열. 칸이 다 차면 2배 크기의 새 배열로 옮긴다."""


class DynamicArray:
    def __init__(self):
        self.capacity = 2
        self.length = 0
        self.slots = [None] * self.capacity

    def append(self, value):
        """맨 끝에 더한다. 보통은 O(1), 넓힐 때만 O(n)."""
        if self.length == self.capacity:
            self._grow()
        self.slots[self.length] = value
        self.length += 1

    def pop(self):
        """맨 끝 값을 꺼낸다. 비어 있으면 None."""
        if self.length == 0:
            return None
        self.length -= 1
        value = self.slots[self.length]
        self.slots[self.length] = None
        return value

    def get(self, index):
        self._check(index)
        return self.slots[index]

    def set(self, index, value):
        self._check(index)
        self.slots[index] = value

    def _check(self, index):
        if index < 0 or index >= self.length:
            raise IndexError("범위를 벗어난 번호")

    def _grow(self):
        bigger = [None] * (self.capacity * 2)
        for i in range(self.length):
            bigger[i] = self.slots[i]
        self.slots = bigger
        self.capacity *= 2
