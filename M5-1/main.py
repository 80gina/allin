"""미니 Redis. 실행: python main.py"""
from hash_map import HashMap

PROMPT = "mini-redis> "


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


def wrong_arguments(command):
    return f"(error) ERR wrong number of arguments for '{command}' command"


def execute(store, words):
    """명령 하나를 실행하고 출력할 글자를 돌려준다."""
    command = words[0]          # 오류 메시지에는 입력한 그대로 쓴다
    name = command.upper()      # 명령어는 대소문자를 구분하지 않는다
    args = len(words) - 1

    if name == "SET":
        if args != 2:
            return wrong_arguments(command)
        store.put(words[1], words[2])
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
        keys = store.keys()
        if not keys:
            return "(empty array)"
        lines = ""
        for number, key in enumerate(keys, start=1):
            if number > 1:
                lines += "\n"
            lines += f'{number}. "{key}"'
        return lines
    else:
        return f"(error) ERR unknown command '{command}'"


def main():
    store = HashMap()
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
