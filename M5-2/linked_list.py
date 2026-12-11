"""이중 연결 리스트. 각 노드가 앞 노드와 뒤 노드를 모두 가리킨다."""


class Node:
    """값 하나와 앞뒤 연결."""

    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class LinkedList:
    """맨 앞(head)과 맨 뒤(tail)를 기억하는 이중 연결 리스트.

    대상 노드를 알고 있으면 삽입, 삭제, 이동은 연결 몇 개만 바꾸면 끝나므로 O(1)이다.
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self.length = 0

    def push_front(self, value):
        """맨 앞에 넣고 그 노드를 돌려준다."""
        node = Node(value)
        self._link_front(node)
        return node

    def push_back(self, value):
        """맨 뒤에 넣고 그 노드를 돌려준다."""
        node = Node(value)
        node.prev = self.tail
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self.length += 1
        return node

    def pop_front(self):
        """맨 앞 값을 꺼낸다. 비어 있으면 None."""
        if self.head is None:
            return None
        node = self.head
        self.remove(node)
        return node.value

    def pop_back(self):
        """맨 뒤 값을 꺼낸다. 비어 있으면 None."""
        if self.tail is None:
            return None
        node = self.tail
        self.remove(node)
        return node.value

    def remove(self, node):
        """이 리스트에 있는 노드를 뺀다. 앞뒤 노드를 서로 이어 주면 된다."""
        if node.prev is None:
            self.head = node.next
        else:
            node.prev.next = node.next
        if node.next is None:
            self.tail = node.prev
        else:
            node.next.prev = node.prev
        node.prev = None
        node.next = None
        self.length -= 1

    def move_to_front(self, node):
        """이 리스트에 있는 노드를 맨 앞으로 옮긴다."""
        if node is self.head:
            return
        self.remove(node)
        self._link_front(node)

    def forward(self):
        """앞에서부터 값을 모은다."""
        values = []
        node = self.head
        while node is not None:
            values.append(node.value)
            node = node.next
        return values

    def backward(self):
        """뒤에서부터 값을 모은다."""
        values = []
        node = self.tail
        while node is not None:
            values.append(node.value)
            node = node.prev
        return values

    def _link_front(self, node):
        node.next = self.head
        if self.head is None:
            self.tail = node
        else:
            self.head.prev = node
        self.head = node
        self.length += 1
