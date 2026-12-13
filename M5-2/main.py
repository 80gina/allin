"""미니 Redis. 실행: python main.py"""
from store import OutOfMemory, Store

PROMPT = "mini-redis> "
NOT_INTEGER = "(error) ERR value is not an integer or out of range"
OOM = "(error) OOM command not allowed when used_memory > 'maxmemory'"
LARGEST = 2 ** 63 - 1


def split_words(line):
    """공백으로 나눈다. 큰따옴표로 감싼 부분은 공백이 있어도 한 단어다."""
    words = []
    current = ""
    in_quotes = False
    has_word = False
    for char in line:
        if char == '"':
            in_quotes = not in_quotes
            has_word = True
        elif char.isspace() and not in_quotes:
            if has_word:
                words.append(current)
                current = ""
                has_word = False
        else:
            current += char
            has_word = True
    if has_word:
        words.append(current)
    return words


def parse_integer(text):
    """정수면 그 값, 아니거나 너무 크면 None. 앞의 - 부호만 허용한다."""
    digits = text[1:] if text.startswith("-") else text
    if not (digits.isascii() and digits.isdigit()) or len(digits) > 19:
        return None
    number = int(text)
    return number if -LARGEST <= number <= LARGEST else None


def wrong_arguments(command):
    return f"(error) ERR wrong number of arguments for '{command}' command"


def unknown(command):
    return f"(error) ERR unknown command '{command}'"


def format_keys(keys):
    if not keys:
        return "(empty array)"
    lines = ""
    for number, key in enumerate(keys, start=1):
        if number > 1:
            lines += "\n"
        lines += f'{number}. "{key}"'
    return lines


def execute(store, words):
    """명령 하나를 실행하고 출력할 글자를 돌려준다."""
    store.purge_expired()       # 어떤 명령이든 먼저 만료된 키를 비운다
    command = words[0]          # 오류 메시지에는 입력한 그대로 쓴다
    name = command.upper()      # 명령어는 대소문자를 구분하지 않는다
    args = len(words) - 1

    if name == "SET":
        if args != 2:
            return wrong_arguments(command)
        try:
            store.set(words[1], words[2])
        except OutOfMemory:
            return OOM
        return "OK"
    elif name == "GET":
        if args != 1:
            return wrong_arguments(command)
        value = store.get(words[1])
        return "(nil)" if value is None else f'"{value}"'
    elif name == "DEL":
        if args != 1:
            return wrong_arguments(command)
        return f"(integer) {1 if store.delete(words[1]) else 0}"
    elif name == "EXISTS":
        if args != 1:
            return wrong_arguments(command)
        return f"(integer) {1 if store.exists(words[1]) else 0}"
    elif name == "DBSIZE":
        if args != 0:
            return wrong_arguments(command)
        return f"(integer) {store.size()}"
    elif name == "KEYS":
        if args != 0:
            return wrong_arguments(command)
        return format_keys(store.keys())
    elif name == "EXPIRE":
        if args != 2:
            return wrong_arguments(command)
        seconds = parse_integer(words[2])
        if seconds is None:
            return NOT_INTEGER
        return f"(integer) {1 if store.expire(words[1], seconds) else 0}"
    elif name == "TTL":
        if args != 1:
            return wrong_arguments(command)
        return f"(integer) {store.ttl(words[1])}"
    elif name == "CONFIG":
        if args != 3:
            return wrong_arguments(command)
        if words[1].upper() == "SET" and words[2].lower() == "maxmemory-policy":
            policy = words[3].lower()
            if policy != "lru" and policy != "lfu":
                return "(error) ERR invalid maxmemory-policy"
            store.policy = policy
            return "OK"
        if words[1].upper() != "SET" or words[2].lower() != "maxmemory":
            return unknown(command)
        limit = parse_integer(words[3])
        if limit is None or limit < 0:
            return NOT_INTEGER
        store.set_maxmemory(limit)
        return "OK"
    elif name == "INFO":
        if args != 1:
            return wrong_arguments(command)
        if words[1].lower() != "memory":
            return unknown(command)
        return (f"used_memory:{store.used_memory}\n"
                f"maxmemory:{store.maxmemory}\n"
                f"evicted_keys:{store.evicted_keys}")
    else:
        return unknown(command)


def main():
    store = Store()
    while True:
        try:
            line = input(PROMPT)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        words = split_words(line)
        if not words:
            continue
        first = words[0].lower()
        if len(words) == 1 and (first == "exit" or first == "quit"):
            break
        print(execute(store, words))


if __name__ == "__main__":
    main()
