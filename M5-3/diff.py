"""두 글을 줄 단위로 비교한다. 가장 긴 공통 부분(LCS)을 찾아 나머지를 삭제/추가로 표시한다."""


def diff_lines(old, new):
    """"  "(공통), "- "(삭제), "+ "(추가)를 붙인 줄 목록. 시간과 메모리는 O(줄 수 × 줄 수)."""
    # length[i][j] = old 의 i번째부터와 new 의 j번째부터가 함께 가지는 가장 긴 줄 수
    length = [[0] * (len(new) + 1) for _ in range(len(old) + 1)]
    for i in range(len(old) - 1, -1, -1):
        for j in range(len(new) - 1, -1, -1):
            if old[i] == new[j]:
                length[i][j] = length[i + 1][j + 1] + 1
            else:
                length[i][j] = max(length[i + 1][j], length[i][j + 1])
    result = []
    i = 0
    j = 0
    while i < len(old) and j < len(new):
        if old[i] == new[j]:
            result.append("  " + old[i])
            i += 1
            j += 1
        elif length[i + 1][j] >= length[i][j + 1]:
            result.append("- " + old[i])
            i += 1
        else:
            result.append("+ " + new[j])
            j += 1
    result += ["- " + line for line in old[i:]]
    result += ["+ " + line for line in new[j:]]
    return result
