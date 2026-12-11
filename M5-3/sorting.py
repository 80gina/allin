"""직접 만든 병합 정렬. 파이썬에 들어 있는 정렬 기능은 쓰지 않는다."""


def merge_sort(items, key):
    """key(항목) 값이 작은 순서로 정렬한 새 목록을 돌려준다.

    반으로 나누고, 각각 정렬한 뒤, 두 줄을 앞에서부터 비교하며 합친다.
    시간 복잡도는 평균과 최악 모두 O(n log n), 추가 메모리는 O(n).
    안정 정렬이다: 값이 같으면 원래 앞에 있던 것이 앞에 남는다.
    """
    if len(items) <= 1:
        return list(items)
    middle = len(items) // 2
    return merge(merge_sort(items[:middle], key), merge_sort(items[middle:], key), key)


def merge(left, right, key):
    """정렬된 두 목록을 하나로 합친다."""
    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if key(right[j]) < key(left[i]):    # 오른쪽이 확실히 작을 때만 오른쪽 (같으면 왼쪽 → 안정)
            result.append(right[j])
            j += 1
        else:
            result.append(left[i])
            i += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result
