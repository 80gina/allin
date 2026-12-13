"""보너스 과제 동작 확인. 실행: python bonus_demo.py"""
from binary_tree import build_complete_tree, inorder, level_order, postorder, preorder
from bst import BST
from deque import Deque
from dynamic_array import DynamicArray

print("== 1. 동적 배열")
array = DynamicArray()
for number in range(1, 6):
    array.append(number * 10)
    print(f"append {number * 10} → 길이 {array.length}, 용량 {array.capacity}")
array.set(0, 99)
print(f"set 0 99 → get 0 = {array.get(0)}")
print(f"pop → {array.pop()}, 길이 {array.length}")

print("== 2. 덱")
deque = Deque()
deque.push_back("B"); deque.push_back("C"); deque.push_front("A")
print("뒤에 B, C / 앞에 A 를 넣음 → 개수", deque.size())
print("pop_front →", deque.pop_front(), "/ pop_back →", deque.pop_back(), "/ 남은 개수", deque.size())

print("== 3. 이진 트리 순회 (값 1~7)")
root = build_complete_tree([1, 2, 3, 4, 5, 6, 7])
print("전위", preorder(root, []))
print("중위", inorder(root, []))
print("후위", postorder(root, []))
print("레벨", level_order(root))

print("== 4. 이진 탐색 트리")
tree = BST()
for value in [50, 30, 70, 20, 40, 60, 80]:
    tree.insert(value)
print("중위 순회", tree.values(), "높이", tree.height())
print("search 60 →", tree.search(60), "/ search 65 →", tree.search(65))
tree.delete(50)
print("delete 50 → 중위 순회", tree.values())
line = BST()
for value in [20, 30, 40, 50, 60, 70, 80]:
    line.insert(value)
print("작은 값부터 넣으면 중위 순회", line.values(), "높이", line.height())
