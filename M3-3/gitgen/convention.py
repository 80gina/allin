"""팀의 커밋 규칙 파일(JSON)을 읽는다.

{"title_prefix": "[영드림]", "types": ["feat", "fix"], "rules": ["요약은 명사로 끝낸다"]}
"""
import json


class ConventionError(Exception):
    pass


def load(path):
    try:
        with open(path, encoding="utf-8-sig") as file:
            data = json.load(file)
    except (OSError, ValueError):
        raise ConventionError(f"규칙 파일을 읽을 수 없습니다: {path} (UTF-8 JSON 이어야 합니다)") from None
    if not isinstance(data, dict):
        raise ConventionError("규칙 파일은 { } 모양이어야 합니다.")
    prefix = data.get("title_prefix", "")
    lists = {name: data.get(name, []) for name in ("types", "rules")}
    if not isinstance(prefix, str) or any(
            not isinstance(v, list) or any(not isinstance(x, str) for x in v) for v in lists.values()):
        raise ConventionError("title_prefix 는 글자, types 와 rules 는 글자 목록이어야 합니다.")
    return {"title_prefix": prefix.strip(), **lists}


def prompt_text(convention):
    """요청문 끝에 붙일 팀 규칙. 기본 형식보다 우선한다."""
    lines = ["[팀 규칙] 위의 형식과 다르면 이 규칙을 따른다."]
    if convention["types"]:
        lines.append("- 종류는 " + ", ".join(convention["types"]) + " 중 하나만 쓴다.")
    lines += [f"- {rule}" for rule in convention["rules"]]
    return "\n".join(lines)


def apply_prefix(title, convention):
    """머리말은 AI에게 맡기지 않고 코드에서 붙인다. 이미 있으면 그대로."""
    prefix = convention["title_prefix"]
    if not prefix or title.startswith(prefix):
        return title
    return f"{prefix} {title}"
