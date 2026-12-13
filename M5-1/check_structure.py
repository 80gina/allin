"""연결 리스트의 양방향 순회와 힙에서 꺼내는 순서를 확인한다."""
from linked_list import LinkedList
from min_heap import MinHeap


def show(title, linked):
    print(f"{title} 앞에서부터:", " ".join(linked.forward()))
    print(f"{title} 뒤에서부터:", " ".join(linked.backward()))


linked = LinkedList()
a = linked.push_back("A")
b = linked.push_back("B")
c = linked.push_back("C")
d = linked.push_back("D")
show("처음", linked)
linked.remove(b)
show("가운데(B)를 지운 뒤", linked)
linked.move_to_front(c)
show("C를 맨 앞으로 옮긴 뒤", linked)

heap = MinHeap()
pairs = [(5, "청소"), (1, "예약 확인"), (9, "마감"), (3, "결제"), (8, "정리")]
for priority, value in pairs:
    print(f"힙에 넣기: ({priority}, {value})")
    heap.push(priority, value)
print("저장된 개수:", heap.size(), "/ 가장 작은 항목:", heap.peek())
while heap.size() > 0:
    print("힙에서 꺼냄:", heap.pop())
