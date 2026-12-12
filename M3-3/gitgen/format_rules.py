"""AI 답을 규칙에 맞게 다듬는다(후처리). 다시 호출하지 않으므로 비용이 늘지 않는다."""
import re

COMMIT_TITLE_MAX = 72
COMMIT_TITLE_GOOD = 50
PR_TITLE_MAX = 80
SECTIONS = ("Why", "What", "How to Test")


def _clean_lines(text):
    lines = [line.rstrip() for line in text.strip().splitlines() if not line.strip().startswith("```")]
    while lines and not lines[0].strip():
        lines.pop(0)
    return lines


def _clean_title(line, limit, notes):
    title = re.sub(r"^\s*(#+\s*|(PR\s*)?(제목|Title)\s*:\s*)", "", line, flags=re.I).strip().strip("\"'*")
    if len(title) > limit:
        notes.append(f"제목이 {len(title)}자라서 {limit}자로 줄였습니다.")
        title = title[: limit - 1].rstrip() + "…"
    return title


def commit_message(answer, files):
    notes = []
    lines = _clean_lines(answer) or ["chore: 변경 사항 정리"]
    title = _clean_title(lines[0], COMMIT_TITLE_MAX, notes)
    if len(title) > COMMIT_TITLE_GOOD:
        notes.append(f"제목이 {len(title)}자입니다. {COMMIT_TITLE_GOOD}자 이내를 권장합니다.")
    bullets = [re.sub(r"^\s*[-*•]\s*", "- ", line) for line in lines[1:] if line.strip()]
    body = "\n".join(line if line.startswith("- ") else f"- {line.strip()}" for line in bullets)
    if not body and files:
        body = "- 변경 파일: " + ", ".join(path for _, path in files[:3])
    return title, body, notes


def pull_request(answer):
    notes = []
    lines = _clean_lines(answer) or ["chore: 변경 사항 정리"]
    found = {name: [] for name in SECTIONS}
    title, current = None, None
    for line in lines:
        header = re.match(r"^\s*#*\s*\**\s*(how to test|why|what)\b[^-]*$", line, re.I)
        if header:
            current = next(n for n in SECTIONS if n.lower() == header[1].lower())
        elif current and line.strip():
            found[current].append("- " + re.sub(r"^\s*([-*•]|\d+\.)\s*", "", line))
        elif title is None and line.strip():
            title = line
    title = _clean_title(title or "chore: 변경 사항 정리", PR_TITLE_MAX, notes)

    for name in SECTIONS:
        if not found[name]:
            found[name] = ["- (AI가 쓰지 않았습니다. 직접 작성하세요.)"]
            notes.append(f"'{name}' 항목이 비어 있어 자리만 만들었습니다.")
    body = "\n\n".join(f"## {name}\n" + "\n".join(found[name]) for name in SECTIONS)
    return title, body, notes
