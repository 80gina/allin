"""덱: 앞과 뒤 양쪽에서 넣고 뺄 수 있는 구조. 5-1의 이중 연결 리스트로 만든다."""
from linked_list import LinkedList


class Deque:
    def __init__(self):
        self.items = LinkedList()

    def push_front(self, value):
        self.items.push_front(value)

    def push_back(self, value):
        self.items.push_back(value)

    def pop_front(self):
        return self.items.pop_front()

    def pop_back(self):
        return self.items.pop_back()

    def size(self):
        return self.items.length
