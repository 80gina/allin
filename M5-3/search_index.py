"""역색인: '단어 → 그 단어가 든 커밋들', '작성자 → 그 사람의 커밋들'을 미리 적어 둔다.

책 뒤의 찾아보기와 같다. 검색할 때 모든 커밋을 읽지 않고 해당 항목만 펼치면 된다.
"""


def tokenize(text):
    """공백으로 나누고 소문자로 바꾼다."""
    return text.lower().split()


class SearchIndex:
    def __init__(self):
        self.by_keyword = {}
        self.by_author = {}

    def add(self, commit):
        """커밋을 만들 때마다 부른다."""
        for word in set(tokenize(commit.message)):    # 같은 단어가 두 번 있어도 한 번만
            self.by_keyword.setdefault(word, []).append(commit.hash)
        self.by_author.setdefault(commit.author, []).append(commit.hash)

    def find_keyword(self, keyword):
        """검색어의 단어를 모두 가진 커밋의 해시 목록 (만든 순서)."""
        words = tokenize(keyword)
        if not words:
            return []
        found = self.by_keyword.get(words[0], [])
        for word in words[1:]:
            others = set(self.by_keyword.get(word, []))
            found = [commit_hash for commit_hash in found if commit_hash in others]
        return list(found)

    def find_author(self, author):
        return list(self.by_author.get(author, []))
