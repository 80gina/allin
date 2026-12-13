"""안전 모드: 비밀값을 가리고, 위험한 파일은 빼고, 보내는 양을 줄인다."""
import re
from dataclasses import dataclass

MAX_FILES = 10
MAX_LINES = 200
MASK = "[가림]"

# 내용 자체를 보내면 안 되는 파일
SECRET_FILES = re.compile(r"(^|/)(\.env(\..+)?|.*\.(pem|key|p12|pfx)|id_rsa|id_ed25519|.*adminsdk.*\.json|credentials.*\.json)$", re.I)

PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S),
    re.compile(r"AIza[0-9A-Za-z_\-]{30,}"),                    # Google
    re.compile(r"\bAQ\.[A-Za-z0-9_\-]{30,}"),                 # Google (새 형식)
    re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}"),                   # sk- 로 시작하는 키
    re.compile(r"\bsb_(secret|publishable)_[A-Za-z0-9_\-]+"),  # Supabase
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),               # GitHub
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),                       # AWS
    re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]+"),  # JWT
    re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"),            # Slack
    re.compile(r"(?i)(?<=bearer )[A-Za-z0-9._\-]{20,}"),        # Authorization: Bearer ...
    re.compile(r"(?<=://)[^/\s:@\"']+:[^/\s@\"']+(?=@)"),         # 주소에 든 아이디:비밀번호
    re.compile(r"\b\d{6}-[1-4]\d{6}\b"),                         # 주민등록번호
    re.compile(r"[\w.+\-]+@[\w\-]+\.[\w.\-]+"),                # 이메일
    re.compile(r"\b01[016789][-. ]?\d{3,4}[-. ]?\d{4}\b"),     # 휴대전화
]
# password = "..." 처럼 이름으로 알 수 있는 값은 값 부분만 가린다
ASSIGNMENT = re.compile(r"""(?i)\b([\w\-]*(password|passwd|secret|token|api[_\-]?key)[\w\-]*["']?\s*[:=]\s*)(["'])(?:(?!\3).){4,}\3""")


@dataclass
class Report:
    masked: int = 0
    skipped: int = 0
    truncated: bool = False


def mask(text):
    count = 0
    for pattern in PATTERNS:
        text, found = pattern.subn(MASK, text)
        count += found
    text, found = ASSIGNMENT.subn(lambda m: f"{m[1]}{m[3]}{MASK}{m[3]}", text)
    return text, count + found


def split_by_file(diff):
    return [part for part in re.split(r"(?m)^(?=diff --git )", diff) if part.strip()]


def _is_secret(part):
    header = part.split("\n", 1)[0]
    return any(SECRET_FILES.search(name.strip('"')) for name in re.findall(r' "?[ab]/(.+?)"?(?= "?[ab]/|$)', header))


def apply(diff, files, max_files=MAX_FILES, max_lines=MAX_LINES):
    report = Report()
    parts = split_by_file(diff)
    allowed = [p for p in parts if not _is_secret(p)]
    report.skipped = len(parts) - len(allowed)

    if len(allowed) > max_files:
        allowed, report.truncated = allowed[:max_files], True
    text, report.masked = mask("".join(allowed))
    lines = text.splitlines()
    if len(lines) > max_lines:
        lines, report.truncated = lines[:max_lines], True

    names = [(state, mask(path)[0]) for state, path in files]
    return "\n".join(lines), names, report
