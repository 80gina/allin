"""이진 트리와 네 가지 순회."""
from deque import Deque


class TreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def build_complete_tree(values):
    """배열의 i번 값의 자식을 2i+1, 2i+2 번으로 연결한다(최소 힙의 저장 방식과 같다)."""
    nodes = [TreeNode(value) for value in values]
    for i in range(len(nodes)):
        if 2 * i + 1 < len(nodes):
            nodes[i].left = nodes[2 * i + 1]
        if 2 * i + 2 < len(nodes):
            nodes[i].right = nodes[2 * i + 2]
    return nodes[0] if nodes else None


def preorder(node, out):
    """나 → 왼쪽 → 오른쪽."""
    if node is not None:
        out.append(node.value)
        preorder(node.left, out)
        preorder(node.right, out)
    return out


def inorder(node, out):
    """왼쪽 → 나 → 오른쪽."""
    if node is not None:
        inorder(node.left, out)
        out.append(node.value)
        inorder(node.right, out)
    return out


def postorder(node, out):
    """왼쪽 → 오른쪽 → 나."""
    if node is not None:
        postorder(node.left, out)
        postorder(node.right, out)
        out.append(node.value)
    return out


def level_order(root):
    """위에서 아래로, 같은 층은 왼쪽부터. 먼저 넣은 것을 먼저 꺼낸다(큐)."""
    out = []
    queue = Deque()
    if root is not None:
        queue.push_back(root)
    while queue.size() > 0:
        node = queue.pop_front()
        out.append(node.value)
        if node.left is not None:
            queue.push_back(node.left)
        if node.right is not None:
            queue.push_back(node.right)
    return out
