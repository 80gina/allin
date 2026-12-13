"""정렬 알고리즘의 실행 시간을 입력 크기별로 비교한다. 실행: python benchmark.py"""
import random
import time

from sorting import insertion_sort, merge_sort, quick_sort


def measure(sort, data):
    start = time.perf_counter()
    sort(data, key=lambda x: x)
    return (time.perf_counter() - start) * 1000


def main():
    random.seed(1)
    print(f"{'입력':<10}{'개수':>8}{'병합(ms)':>12}{'퀵(ms)':>12}{'삽입(ms)':>12}")
    for size in (100, 1000, 5000):
        for label, data in (("무작위", [random.random() for _ in range(size)]), ("정렬됨", list(range(size)))):
            times = [measure(sort, data) for sort in (merge_sort, quick_sort, insertion_sort)]
            print(f"{label:<10}{size:>8}" + "".join(f"{t:>12.2f}" for t in times))


if __name__ == "__main__":
    main()
