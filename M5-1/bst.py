"""이진 탐색 트리: 왼쪽은 더 작은 값, 오른쪽은 더 큰 값."""
from binary_tree import TreeNode, inorder


class BST:
    def __init__(self):
        self.root = None

    def insert(self, value):
        """이미 있는 값이면 False."""
        if self.root is None:
            self.root = TreeNode(value)
            return True
        node = self.root
        while True:
            if value == node.value:
                return False
            side = "left" if value < node.value else "right"
            child = getattr(node, side)
            if child is None:
                setattr(node, side, TreeNode(value))
                return True
            node = child

    def search(self, value):
        node = self.root
        while node is not None and node.value != value:
            node = node.left if value < node.value else node.right
        return node is not None

    def delete(self, value):
        """없는 값이면 False."""
        if not self.search(value):
            return False
        self.root = self._delete(self.root, value)
        return True

    def _delete(self, node, value):
        if value < node.value:
            node.left = self._delete(node.left, value)
        elif value > node.value:
            node.right = self._delete(node.right, value)
        elif node.left is None:
            return node.right
        elif node.right is None:
            return node.left
        else:
            smallest = node.right            # 자식이 둘이면 오른쪽에서 가장 작은 값을 올린다
            while smallest.left is not None:
                smallest = smallest.left
            node.value = smallest.value
            node.right = self._delete(node.right, smallest.value)
        return node

    def values(self):
        return inorder(self.root, [])

    def height(self, node="root"):
        node = self.root if node == "root" else node
        if node is None:
            return 0
        return 1 + max(self.height(node.left), self.height(node.right))
