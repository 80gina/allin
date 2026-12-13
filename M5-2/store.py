"""메모리 상한(LRU)과 만료 시간(TTL)이 있는 저장소.

5-1에서 만든 세 자료구조를 고치지 않고 그대로 쓴다.
- HashMap    : 키 → Record (값을 바로 찾는다)
- LinkedList : 키를 최근 사용한 순서로 둔다. 맨 앞이 방금 쓴 키, 맨 뒤가 가장 오래된 키
- MinHeap    : (만료 시각, 키). 가장 먼저 만료될 것이 맨 위에 있다
"""
import math
import time

from hash_map import HashMap
from linked_list import LinkedList
from min_heap import MinHeap


class Record:
    """키 하나에 딸린 정보."""

    def __init__(self, value, size, node):
        self.value = value
        self.size = size          # 키와 값의 UTF-8 바이트 수 합
        self.node = node          # 사용 순서 목록에서의 내 자리. 이것이 있어 O(1)에 옮긴다
        self.expire_at = None     # 만료 시각. None이면 만료 없음
        self.uses = 1             # 사용한 횟수(LFU에서 쓴다)


class OutOfMemory(Exception):
    """키와 값 한 쌍이 상한보다 크다."""


def byte_size(key, value):
    return len(key.encode("utf-8")) + len(value.encode("utf-8"))


class Store:
    def __init__(self, clock=time.monotonic):
        self.records = HashMap()
        self.order = LinkedList()
        self.expirations = MinHeap()
        self.clock = clock
        self.used_memory = 0
        self.maxmemory = 0        # 0은 무제한
        self.evicted_keys = 0     # 상한 때문에 비운 키의 수 (만료로 지운 것은 세지 않는다)
        self.policy = "lru"       # 비울 대상을 고르는 기준: "lru" 또는 "lfu"

    # ----- 만료 -----
    def purge_expired(self):
        """힙의 맨 위부터, 시각이 지난 항목을 모두 정리한다. 명령을 실행하기 전에 부른다."""
        now = self.clock()
        while self.expirations.size() > 0 and self.expirations.peek()[0] <= now:
            expire_at, key = self.expirations.pop()
            record = self.records.get(key)
            # 힙에는 옛 정보가 남아 있을 수 있다(키를 지웠거나 만료 시간을 바꾼 경우).
            # 지금 기록된 만료 시각과 같을 때만 지운다.
            if record is not None and record.expire_at == expire_at:
                self.delete(key)

    def expire(self, key, seconds):
        """만료 시간을 정한다. 키가 없으면 False."""
        record = self.records.get(key)
        if record is None:
            return False
        if seconds <= 0:
            self.delete(key)
        else:
            record.expire_at = self.clock() + seconds
            self.expirations.push(record.expire_at, key)
        return True

    def ttl(self, key):
        """남은 초(올림). 만료 없음은 -1, 없는 키는 -2."""
        record = self.records.get(key)
        if record is None:
            return -2
        if record.expire_at is None:
            return -1
        return math.ceil(record.expire_at - self.clock())

    # ----- 저장과 조회 -----
    def set(self, key, value):
        """저장한다. 덮어쓰면 만료 시간은 없어진다."""
        size = byte_size(key, value)
        if self.maxmemory > 0 and size > self.maxmemory:
            raise OutOfMemory()   # 아무것도 바꾸기 전에 거절하므로 기존 값이 그대로 남는다
        record = self.records.get(key)
        if record is None:
            self.records.put(key, Record(value, size, self.order.push_front(key)))
            self.used_memory += size
        else:
            self.used_memory += size - record.size
            record.value = value
            record.size = size
            record.expire_at = None
            record.uses += 1
            self.order.move_to_front(record.node)
        self.evict(keep=key)

    def get(self, key):
        """값을 돌려주고 '방금 사용함'으로 표시한다. 없으면 None."""
        record = self.records.get(key)
        if record is None:
            return None
        record.uses += 1
        self.order.move_to_front(record.node)
        return record.value

    def delete(self, key):
        """데이터, 사용 순서, 사용량에서 함께 지운다. 힙의 옛 항목은 나중에 무시된다."""
        record = self.records.get(key)
        if record is None:
            return False
        self.order.remove(record.node)
        self.used_memory -= record.size
        self.records.delete(key)
        return True

    def exists(self, key):
        return self.records.exists(key)

    def size(self):
        return self.records.size()

    def keys(self):
        return self.records.keys()

    # ----- 메모리 상한 -----
    def set_maxmemory(self, limit):
        self.maxmemory = limit
        self.evict()

    def evict(self, keep=None):
        """상한을 넘으면 정책이 고른 키부터 지운다. 흐름은 같고 고르는 기준만 다르다."""
        while self.maxmemory > 0 and self.used_memory > self.maxmemory:
            self.delete(self.victim(keep))
            self.evicted_keys += 1

    def victim(self, keep):
        """지울 키를 고른다.

        LRU: 목록의 맨 뒤(가장 오래 쓰지 않은 키). O(1).
        LFU: 사용 횟수가 가장 적은 키. 횟수가 같으면 더 오래 쓰지 않은 키. 목록을 훑으므로 O(n).
             방금 저장한 키(keep)는 횟수가 1이라 바로 지워지지 않도록 뺀다.
        """
        if self.policy == "lru":
            return self.order.tail.value
        chosen = None
        fewest = 0
        node = self.order.tail
        while node is not None:
            if node.value != keep:
                uses = self.records.get(node.value).uses
                if chosen is None or uses < fewest:
                    chosen = node.value
                    fewest = uses
            node = node.prev
        return keep if chosen is None else chosen
