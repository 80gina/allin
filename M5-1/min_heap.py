"""최소 힙. 우선순위 숫자가 가장 작은 항목이 항상 맨 위에 있다.

배열로 이진 트리를 표현한다. i번 항목의 부모는 (i-1)//2번, 자식은 2i+1번과 2i+2번이다.
"""


class MinHeap:
    def __init__(self):
        self.items = []  # (우선순위, 값) 쌍. 끝에 넣고 끝에서만 뺀다

    def push(self, priority, value):
        """맨 끝에 넣고 제자리까지 올려 보낸다."""
        self.items.append((priority, value))
        self._sift_up(len(self.items) - 1)

    def peek(self):
        """가장 작은 항목을 보기만 한다. 비어 있으면 None."""
        return self.items[0] if self.items else None

    def pop(self):
        """가장 작은 항목을 꺼낸다. 비어 있으면 None."""
        if not self.items:
            return None
        last = self.items.pop()
        if not self.items:
            return last
        smallest = self.items[0]
        self.items[0] = last  # 맨 끝 항목을 맨 위에 올리고 내려 보낸다
        self._sift_down(0)
        return smallest

    def size(self):
        return len(self.items)

    def _sift_up(self, i):
        """부모보다 작으면 자리를 바꾸며 올라간다."""
        while i > 0:
            parent = (i - 1) // 2
            if self.items[i][0] >= self.items[parent][0]:
                break
            self.items[i], self.items[parent] = self.items[parent], self.items[i]
            i = parent

    def _sift_down(self, i):
        """자식 중 더 작은 쪽이 나보다 작으면 자리를 바꾸며 내려간다."""
        while True:
            smallest = i
            left, right = 2 * i + 1, 2 * i + 2
            if left < len(self.items) and self.items[left][0] < self.items[smallest][0]:
                smallest = left
            if right < len(self.items) and self.items[right][0] < self.items[smallest][0]:
                smallest = right
            if smallest == i:
                return
            self.items[i], self.items[smallest] = self.items[smallest], self.items[i]
            i = smallest
